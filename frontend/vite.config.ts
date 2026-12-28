import { defineConfig } from 'vite'
import { svelte } from '@sveltejs/vite-plugin-svelte'
import { VitePWA } from 'vite-plugin-pwa'
import { createHash } from 'node:crypto'
import { readFile } from 'node:fs/promises'
import { join } from 'node:path'

export default defineConfig({
  base: '/pokelu/',
  plugins: [svelte(), VitePWA({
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
      globPatterns: ['**/*.{html,js,css,svg,png,webp,woff2,webmanifest,json}'],
      maximumFileSizeToCacheInBytes: 30_000_000,
      manifestTransforms: [async files => {
        const manifest = await Promise.all(files.map(async file => {
          const bytes = await readFile(join('dist', file.url))
          const revision = createHash('sha256').update(bytes).digest('hex')
          return { ...file, revision }
        }))
        return { manifest, warnings: [] }
      }]
    }
  })]
})
