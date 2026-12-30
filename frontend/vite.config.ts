import { defineConfig } from 'vite'
import { svelte } from '@sveltejs/vite-plugin-svelte'
import { VitePWA } from 'vite-plugin-pwa'
import { createHash } from 'node:crypto'
import { readFile } from 'node:fs/promises'
import { existsSync } from 'node:fs'
import { join } from 'node:path'

export default defineConfig(({mode}) => {
  const local = mode === 'private-preview'
  const voicePreview = mode === 'voice-preview'
  const namesDir = voicePreview ? '../scripts/tmp/voices/names' : 'src/assets/names'
  const voices = voicePreview || existsSync(namesDir)
  const riddlesDir = 'src/assets/riddles'
  const riddleVoices = existsSync(join(riddlesDir, 'manifest.json'))
  const outDir = voicePreview ? '../scripts/tmp/voice-site/pokelu' : local ? '../scripts/tmp/site/pokelu' : 'dist'
  const artDir = local ? '../scripts/tmp/local-art' : 'src/assets/pokemon'
  return {
  define: { __SAVED_NAME_AUDIO__: JSON.stringify(voices), __SAVED_RIDDLE_AUDIO__: JSON.stringify(riddleVoices) },
  build: { outDir, ...(voicePreview ? { emptyOutDir: true } : {}) },
  base: '/pokelu/',
  plugins: [svelte(), {
    name: 'pokelu-local-art',
    apply: 'build',
    async generateBundle() {
      if (riddleVoices) {
        const manifest = JSON.parse(await readFile(join(riddlesDir, 'manifest.json'), 'utf8'))
        const approved = (manifest.distributionAuthorized === true && manifest.permissionReference?.trim()) ||
          (manifest.mvpUseApproved === true && manifest.mvpUseReference?.trim())
        if (!approved || manifest.entries?.length !== 453 || manifest.playbackRate !== 1.25) {
          throw new Error('Narraciones incompletas o sin aprobación provisional')
        }
        this.emitFile({type: 'asset', fileName: 'art/riddles/manifest.json', source: JSON.stringify(manifest)})
        for (let id = 1; id <= 151; id++) for (const [level, suffix] of ['easy', 'medium', 'hard'].entries()) {
          const row = manifest.entries[(id - 1) * 3 + level]
          const file = String(id).padStart(3, '0') + '-' + suffix + '.mp3'
          if (row.id !== id || row.file !== file) throw new Error('Registro de narración incorrecto')
          const source = await readFile(join(riddlesDir, file))
          if (row.sha256 !== createHash('sha256').update(source).digest('hex')) throw new Error('Narración modificada')
          this.emitFile({type: 'asset', fileName: 'art/riddles/' + file, source})
        }
      }
      if (voices) {
        const directory = namesDir
        const manifest = JSON.parse(await readFile(join(directory, 'manifest.json'), 'utf8'))
        if (manifest.schemaVersion !== 1 || !Array.isArray(manifest.entries) || manifest.entries.length !== 151) {
          throw new Error('Faltan los 151 audios de nombres para la vista previa')
        }
        const licensed = manifest.distributionAuthorized === true &&
          typeof manifest.permissionReference === 'string' && !!manifest.permissionReference.trim()
        const provisional = manifest.mvpUseApproved === true &&
          typeof manifest.mvpUseReference === 'string' && !!manifest.mvpUseReference.trim()
        if (!voicePreview && !licensed && !provisional) {
          throw new Error('Falta autorización o aprobación provisional del MVP para publicar los audios')
        }
        this.emitFile({ type: 'asset', fileName: 'art/names/manifest.json', source: JSON.stringify(manifest) })
        for (let id = 1; id <= 151; id++) {
          const row = manifest.entries[id - 1]
          const file = String(id).padStart(3, '0') + '.wav'
          if (row.id !== id || row.file !== file) throw new Error('Registro de audio incorrecto: ' + id)
          const source = await readFile(join(directory, file))
          if (row.sha256 !== createHash('sha256').update(source).digest('hex')) throw new Error('Audio modificado: ' + id)
          this.emitFile({ type: 'asset', fileName: 'art/names/' + file, source })
        }
      }
      const checksums = local ? JSON.parse(await readFile(join(artDir, 'complete.json'), 'utf8')) : null
      for (let id = 1; id <= 151; id++) {
        const file = String(id).padStart(3, '0') + '.webp'
        const source = await readFile(join(artDir, file))
        if (local && checksums[file] !== createHash('sha256').update(source).digest('hex')) {
          throw new Error('Imagen de vista previa incorrecta: ' + file)
        }
        this.emitFile({type: 'asset', fileName: 'art/pokemon/' + file, source})
      }
    }
  }, VitePWA({
    strategies: 'injectManifest',
    srcDir: 'worker',
    filename: 'sw.ts',
    injectRegister: false,
    includeManifestIcons: false,
    manifest: {
      name: 'Poke Lu', short_name: 'Poke Lu', lang: 'es',
      start_url: './', scope: './', display: 'standalone',
      background_color: '#fff7fc', theme_color: '#fff7fc',
      icons: [192,512].map(n => ({
        src: 'icon-' + n + '.png', sizes: n + 'x' + n, type: 'image/png'
      }))
    },
    injectManifest: {
      globPatterns: ['**/*.{html,js,css,svg,png,webp,wav,mp3,woff2,webmanifest,json}'],
      maximumFileSizeToCacheInBytes: 30_000_000,
      manifestTransforms: [async files => {
        const manifest = await Promise.all(files.map(async file => {
          const bytes = await readFile(join(outDir, file.url))
          const revision = createHash('sha256').update(bytes).digest('hex')
          return { ...file, revision }
        }))
        return { manifest, warnings: [] }
      }]
    }
  })]
  }
})
