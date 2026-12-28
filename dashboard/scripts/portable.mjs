import { copyFile } from 'node:fs/promises'
for (const name of ['demo.mjs', 'Start-Fortitude.cmd']) {
  await copyFile(new URL(name, import.meta.url), new URL('../dist/' + name, import.meta.url))
}
