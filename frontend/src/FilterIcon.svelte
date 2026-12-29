<script lang="ts">
  import type { Field } from './lib/game'
  let { field }: { field: Field } = $props()
</script>

<svg width="34" height="34" viewBox="0 0 40 40" fill="white" stroke="#503867" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  {#if field === 'colors'}
    <path d="M22 4C3 3-3 29 16 35C27 38 27 32 24 28Q22 23 29 23C42 23 35 5 22 4Z"/>
    <g stroke="none">
      <circle cx="12" cy="23" r="3.5" fill="#ff86aa"/><circle cx="15" cy="14" r="3.5" fill="#f8bc36"/>
      <circle cx="24" cy="11" r="3.5" fill="#73cfac"/><circle cx="30" cy="17" r="3" fill="#9c8be7"/>
    </g>
  {:else if field === 'types'}
    <path fill="#ffd260" d="M19 4H31L23 16H34L13 37L17 23H6Z"/>
    <path stroke="white" d="M20 9L15 17"/>
  {:else if field === 'animals'}
    <g fill="#f6a6be">
      <ellipse cx="8" cy="17" rx="4" ry="5"/><ellipse cx="15" cy="9" rx="4" ry="5"/>
      <ellipse cx="25" cy="9" rx="4" ry="5"/><ellipse cx="32" cy="17" rx="4" ry="5"/>
      <path d="M20 17Q14 17 9 27Q5 37 16 34L20 33L24 34Q35 37 31 27Q26 17 20 17Z"/>
    </g>
  {:else if field === 'traits'}
    <path fill="#b6dcff" d="M6 33Q4 17 17 14Q29 11 34 4Q37 15 29 20L34 19Q33 27 23 28L28 30Q24 37 6 33Z"/>
    <path fill="none" d="M7 32L16 24L22 20"/>
  {:else if field === 'habitat'}
    <path fill="#ffd8a2" d="M17 23H23V36H17Z"/>
    <path fill="#88debc" d="M20 3L8 18H13L5 29H35L27 18H32Z"/>
    <path stroke="#fff" d="M20 10L17 14"/>
  {:else if field === 'evolutionStage'}
    <path fill="#89e2b7" d="M20 24Q19 5 35 6Q37 23 20 24Z"/>
    <path fill="#c5e580" d="M20 27Q5 28 5 12Q19 12 20 27Z"/>
    <path fill="none" d="M20 34V23L28 15M20 27L13 20M12 35H28"/>
  {:else if field === 'special'}
    <path fill="#ffdb6d" d="M20 3L26 13L37 15L29 24L31 35L20 30L9 35L11 24L3 15L14 13Z"/>
    <path d="M16 19V21M24 19V21"/>
  {:else}
    <g transform="rotate(45 20 20)">
      <rect x="12" y="2" width="16" height="36" rx="3" fill="#ceb3ff"/>
      <path d="M13 9H19M13 16H17M13 23H19M13 30H17"/>
    </g>
  {/if}
</svg>
