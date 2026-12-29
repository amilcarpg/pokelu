import asyncio
import json

import httpx
import pytest
from fastapi import HTTPException

from app import main, detective


def test_api_validation_and_budget(monkeypatch):
    calls = []
    async def provider(body):
        calls.append(body)
        return detective.GuessResponse(pokemonId=7, reason="Parece una tortuga azul.")
    monkeypatch.setattr(main, "ask_mistral", provider)
    monkeypatch.setattr(main, "budget", detective.Budget())
    async def check():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=main.app), base_url="http://test") as client:
            payload = {"clues": ["Es azul"], "candidateIds": [7, 8]}
            assert (await client.post('/detective/guess', json=payload)).status_code == 403
            headers = {"Origin": "https://amilcarpg.github.io"}
            for invalid in [[], [152], [True], [7, 7]]:
                assert (await client.post('/detective/guess', json={**payload, "candidateIds": invalid}, headers=headers)).status_code == 422
            assert not calls
            assert (await client.post('/detective/guess', content='x' * 17000, headers=headers)).status_code == 413
            invalid = await client.post('/detective/guess', json={**payload, "clues": ['secret' * 100]}, headers=headers)
            assert invalid.status_code == 422 and 'secret' not in invalid.text
            answer = await client.post('/detective/guess', json=payload, headers=headers)
            assert answer.json()['pokemonId'] == 7
            # Model output is independently checked against the permitted IDs.
            assert (await client.post('/detective/guess', json={**payload, 'candidateIds': [8]}, headers=headers)).status_code == 502
            main.budget.requests.extend([detective.monotonic()] * 6)
            assert (await client.post('/detective/guess', json=payload, headers=headers)).status_code == 429
    asyncio.run(check())


def test_daily_budget_and_missing_configuration(monkeypatch):
    budget = detective.Budget()
    budget.requests.extend([detective.monotonic() - 120] * 20)
    with pytest.raises(HTTPException) as error:
        budget.take()
    assert error.value.status_code == 429
    monkeypatch.delenv('MISTRAL_API_KEY', raising=False)
    async def check():
        with pytest.raises(HTTPException) as error:
            await detective.ask_mistral(detective.GuessRequest(clues=['azul'], candidateIds=[7]))
        assert error.value.status_code == 503
    asyncio.run(check())


@pytest.mark.parametrize('status,content,expected', [
    (200, '{"pokemonName":"Squirtle","reason":"Tortuga azul"}', 200),
    (200, '{"pokemonName":"Pikachu","reason":"Fuera de candidatos"}', 502),
    (200, '{"pokemonName":"Chikorita","reason":"Otra generación"}', 502),
    (200, '{"pokemonName":"Inventado","reason":"Nombre inexistente"}', 502),
    (200, '{"pokemonId":13,"reason":"No aceptar numeración del modelo"}', 502),
    (200, 'texto inválido', 502), (402, '', 503), (429, '', 429),
])
def test_provider_contract(monkeypatch, status, content, expected):
    real_client = httpx.AsyncClient
    def handler(request):
        sent = json.loads(request.content)
        assert sent['model'] == 'ministral-8b-2512'
        assert json.loads(sent['messages'][1]['content']) == {'clues': ['azul'], 'candidateNames': ['Squirtle', 'Wartortle']}
        return httpx.Response(status, json={'choices': [{'message': {'content': content}}]})
    monkeypatch.setenv('MISTRAL_API_KEY', 'test-only')
    monkeypatch.setattr(detective.httpx, 'AsyncClient', lambda **kwargs: real_client(transport=httpx.MockTransport(handler), **kwargs))
    async def check():
        body = detective.GuessRequest(clues=['azul'], candidateIds=[7, 8])
        if expected == 200:
            assert (await detective.ask_mistral(body)).pokemonId == 7
        else:
            with pytest.raises(HTTPException) as error:
                await detective.ask_mistral(body)
            assert error.value.status_code == expected
    asyncio.run(check())


def test_name_catalog_matches_source():
    from pathlib import Path
    original = json.loads((Path(__file__).parents[2] / 'scripts/data/species.json').read_text(encoding='utf-8'))
    assert detective.CATALOG == [{'id': row['id'], 'name': row['name']} for row in original['entries']]
    assert len(detective.NAME_IDS) == 151


@pytest.mark.parametrize('ids,expected', [
    (list(range(1,152)), {'clues': ['azul']}),
    (list(range(2,152)), {'clues': ['azul'], 'excludedNames': ['Bulbasaur']}),
])
def test_compact_context_without_catalog(monkeypatch, ids, expected):
    real_client = httpx.AsyncClient
    def handler(request):
        sent = json.loads(request.content)
        assert json.loads(sent['messages'][1]['content']) == expected
        return httpx.Response(200,json={'choices':[{'message':{'content':'{"pokemonName":"Wartortle","reason":"Tortuga azul"}'}}]})
    monkeypatch.setenv('MISTRAL_API_KEY', 'test-only')
    monkeypatch.setattr(detective.httpx,'AsyncClient',lambda **kwargs:real_client(transport=httpx.MockTransport(handler),**kwargs))
    async def check():
        answer=await detective.ask_mistral(detective.GuessRequest(clues=['azul'],candidateIds=ids))
        assert answer.pokemonId == 8
    asyncio.run(check())
