import assert from 'node:assert/strict'
import { resolve } from 'node:path'
import test from 'node:test'

import { checkPrettier } from '../scripts/check_prettier.mjs'

for (const target of ['web', 'mobile']) {
  test(`${target}: 暂存路径转为包相对路径，空格不经 shell 解释`, () => {
    const root = resolve('fixture with spaces')
    const directory = resolve(root, 'ruoyi-fastapi-frontend/vue3', target)
    const files = ['src/a b.vue', 'pnpm-lock.yaml', '.prettierrc.json']
    const calls = []
    const status = checkPrettier(
      target,
      files.map((file) => `ruoyi-fastapi-frontend/vue3/${target}/${file}`),
      {
        root,
        run: (...args) => {
          calls.push(args)
          return { status: 0 }
        },
      }
    )
    assert.equal(status, 0)
    assert.deepEqual(calls, [[
      process.execPath,
      [resolve(directory, 'node_modules/prettier/bin/prettier.cjs'), '--check', '--ignore-unknown', '--', ...files],
      { cwd: directory, stdio: 'inherit', shell: false },
    ]])
  })
}

test('无文件不启动检查', () => {
  assert.equal(checkPrettier('web', [], { run: () => assert.fail('不应调用') }), 0)
})

test('非法目标和跨包文件失败，不能检查或执行仓库外路径', () => {
  for (const [target, files] of [
    ['invalid', []],
    ['web', ['ruoyi-fastapi-frontend/vue3/mobile/src/a.vue']],
    ['web', ['../outside.js']],
  ]) {
    const messages = []
    assert.equal(checkPrettier(target, files, {
      run: () => assert.fail('不应调用'),
      report: (message) => messages.push(message),
    }), 2)
    assert.equal(messages.length, 1)
  }
})

for (const status of [0, 1, 2]) {
  test(`保留 Prettier 退出码 ${status}`, () => {
    assert.equal(checkPrettier('web', ['ruoyi-fastapi-frontend/vue3/web/src/a.vue'], {
      run: () => ({ status }),
    }), status)
  })
}

test('进程启动失败或被信号终止不能冒充通过', () => {
  const messages = []
  for (const result of [{ status: null, error: new Error('not found') }, { status: null, signal: 'SIGTERM' }]) {
    assert.equal(checkPrettier('web', ['ruoyi-fastapi-frontend/vue3/web/src/a.vue'], {
      run: () => result,
      report: (message) => messages.push(message),
    }), 1)
  }
  assert.deepEqual(messages, ['Prettier 启动失败：not found'])
})
