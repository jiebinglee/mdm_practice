"""生成给 AI 阅读的项目目录树（过滤噪音、折叠大目录、输出 UTF-8 文件）。

用法:
    python tree.py                 # 扫描当前目录，输出到 tree.txt
    python tree.py path/to/proj    # 扫描指定目录
    python tree.py -d 6 -o out.txt # 指定深度和输出文件
    python tree.py --no-gitignore  # 不读取 .gitignore
"""
import argparse
import os
import sys
from fnmatch import fnmatch

# ---------- 1. 目录/文件黑名单（精确名或通配符）----------
IGNORE_DIRS = {
    # 版本控制 / IDE
    '.git', '.idea', '.vscode', '.vs',
    # Python 缓存与虚拟环境
    '__pycache__', '.venv', 'venv', 'env', '.ruff_cache', '.pytest_cache',
    '.mypy_cache', '.tox', '.ipynb_checkpoints', 'site-packages',
    # Node / 前端产物
    'node_modules', 'dist', '.next', '.nuxt', '.turbo', '.cache', '.parcel-cache',
    # 构建 / 测试报告 / 覆盖率
    'build', 'target', 'coverage', 'htmlcov', 'out',
    # 日志 / 运行时数据
    'logs', 'tmp', 'temp',
    # 本项目的运行时数据目录（上传、下载、回收站、生成物）
    'vf_admin',
}

IGNORE_PATTERNS = [
    '.venv*', 'venv*',          # .venv-pg / .venv-pg313 ...
    '*.egg-info', '*.dist-info',
    '*.pyc', '*.pyo', '*.pyd', '*.so', '*.dll', '*.exe',
    '*.log', '*.tmp', '*.bak', '*.swp',
    '*.lock', 'pnpm-lock.yaml', 'package-lock.json', 'yarn.lock',
    '*.dot',                    # 自动生成的类图/包图
    '*.ttf', '*.woff', '*.woff2', '*.eot',
    '*.png', '*.jpg', '*.jpeg', '*.gif', '*.ico', '*.svg', '*.webp',
    '.DS_Store', 'Thumbs.db', 'CACHEDIR.TAG',
    '.env.*.local', '*.local',
]

# ---------- 2. 折叠目录：只显示文件数，不展开（对理解架构帮助不大）----------
COLLAPSE_DIRS = {
    'tests', 'test', '__tests__', 'fixtures', 'snapshots',
    'migrations', 'seeds', 'public', 'static', 'assets',
}

MAX_DEPTH = 6          # 最大深度
MAX_ENTRIES = 40       # 单个目录最多显示多少项，超出折叠
HASH_NAME_LEN = 12     # 纯数字且长度 >= 此值的文件名视为缓存哈希，忽略


def load_gitignore(root):
    """极简 .gitignore 解析：只取普通行，跳过注释、否定规则、带路径的规则。"""
    patterns = []
    path = os.path.join(root, '.gitignore')
    if not os.path.isfile(path):
        return patterns
    try:
        with open(path, encoding='utf-8', errors='ignore') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith(('#', '!')):
                    continue
                line = line.rstrip('/')
                if '/' in line:      # 带路径的规则这里不处理，避免误杀
                    continue
                patterns.append(line)
    except OSError:
        pass
    return patterns


def should_ignore(name, is_dir, extra_patterns):
    if is_dir and name in IGNORE_DIRS:
        return True
    if name.isdigit() and len(name) >= HASH_NAME_LEN:
        return True
    for p in IGNORE_PATTERNS:
        if fnmatch(name, p):
            return True
    for p in extra_patterns:
        if fnmatch(name, p):
            return True
    return False


def count_files(path):
    total = 0
    for _, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        total += len(files)
    return total


def list_dir(path, extra_patterns):
    try:
        entries = os.listdir(path)
    except (PermissionError, OSError):
        return []
    result = []
    for name in entries:
        full = os.path.join(path, name)
        is_dir = os.path.isdir(full) and not os.path.islink(full)
        if not should_ignore(name, is_dir, extra_patterns):
            result.append((name, full, is_dir))
    # 目录在前，文件在后，各自按名称排序
    result.sort(key=lambda x: (not x[2], x[0].lower()))
    return result


def walk(path, lines, stats, extra_patterns, max_depth, prefix='', depth=0):
    if depth >= max_depth:
        return
    items = list_dir(path, extra_patterns)
    hidden = 0
    if len(items) > MAX_ENTRIES:
        hidden = len(items) - MAX_ENTRIES
        items = items[:MAX_ENTRIES]

    for i, (name, full, is_dir) in enumerate(items):
        last = (i == len(items) - 1) and hidden == 0
        branch = '└── ' if last else '├── '
        child_prefix = prefix + ('    ' if last else '│   ')

        if is_dir:
            stats['dirs'] += 1
            if name in COLLAPSE_DIRS:
                lines.append(f'{prefix}{branch}{name}/  [已折叠: {count_files(full)} 个文件]')
                continue
            lines.append(f'{prefix}{branch}{name}/')
            walk(full, lines, stats, extra_patterns, max_depth, child_prefix, depth + 1)
        else:
            stats['files'] += 1
            lines.append(f'{prefix}{branch}{name}')

    if hidden:
        lines.append(f'{prefix}└── ... 还有 {hidden} 项未显示')


def main():
    parser = argparse.ArgumentParser(description='生成给 AI 看的项目目录树')
    parser.add_argument('root', nargs='?', default='.', help='项目根目录')
    parser.add_argument('-d', '--depth', type=int, default=MAX_DEPTH, help='最大深度')
    parser.add_argument('-o', '--output', default='tree.txt', help='输出文件（UTF-8）')
    parser.add_argument('--no-gitignore', action='store_true', help='不读取 .gitignore')
    args = parser.parse_args()

    root = os.path.abspath(args.root)
    extra = [] if args.no_gitignore else load_gitignore(root)

    lines = [os.path.basename(root) + '/']
    stats = {'dirs': 0, 'files': 0}
    walk(root, lines, stats, extra, args.depth)
    lines.append('')
    lines.append(f'# {stats["dirs"]} 个目录, {stats["files"]} 个文件 (深度<={args.depth})')

    text = '\n'.join(lines)
    with open(args.output, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text + '\n')

    # 同时打印到控制台（Windows 下避免编码报错）
    try:
        print(text)
    except UnicodeEncodeError:
        sys.stdout.buffer.write((text + '\n').encode('utf-8', errors='replace'))
    print(f'\n已写入 {args.output}')


if __name__ == '__main__':
    main()
