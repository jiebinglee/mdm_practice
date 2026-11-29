import { spawnSync } from 'node:child_process'
import { isAbsolute, relative, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const ROOT = fileURLToPath(new URL('../../', import.meta.url))

// 在包目录运行已有 Prettier，保证暂存文件检查与 format:check 使用相同的配置和忽略规则。
export function checkPrettier(
  target,
  files,
  { root = ROOT, run = spawnSync, report = console.error } = {}
) {
  if (!['web', 'mobile'].includes(target)) {
    report('用法：check_prettier.mjs <web|mobile> <仓库相对文件路径...>')
    return 2
  }
  const directory = resolve(root, 'ruoyi-fastapi-frontend/vue3', target)
  const paths = files.map((file) => relative(directory, resolve(root, file)).replaceAll('\\', '/'))
  if (
    paths.some((file) => !file || file === '..' || file.startsWith('../') || isAbsolute(file))
  ) {
    report('拒绝检查目标包以外的文件')
    return 2
  }
  if (!paths.length) return 0

  const result = run(
    process.execPath,
    [resolve(directory, 'node_modules/prettier/bin/prettier.cjs'), '--check', '--ignore-unknown', '--', ...paths],
    { cwd: directory, stdio: 'inherit', shell: false }
  )
  if (result.error) report(`Prettier 启动失败：${result.error.message}`)
  return result.status ?? 1
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  process.exitCode = checkPrettier(process.argv[2], process.argv.slice(3))
}
