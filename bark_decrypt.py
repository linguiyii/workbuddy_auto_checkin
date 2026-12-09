#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bark_decrypt.py —— 把 wb_auto.py 加密推送的 Bark 正文解回明文。

加密约定（与 wb_auto.py 保持一致）：
  AES-256-CBC + PKCS7；IV 随机 16 字节，贴在密文最前面；
  整体 base64 后加前缀 aes256cbc:，便于人工识别。

用法：
    python bark_decrypt.py "aes256cbc:xxxxxxxx"          # 从通知里复制的正文
    Get-Clipboard | python bark_decrypt.py               # 管道输入
    python bark_decrypt.py --key 64位hex "aes256cbc:...": # 显式指定密钥
密钥默认取环境变量 BARK_AES_KEY（支持 64 位 hex / base64 / 任意口令）。

依赖：pycryptodome（pip install pycryptodome）。
"""

import base64
import os
import sys

from wb_auto import CIPHER_PREFIX, aes_key_bytes


def decrypt_text(text, key):
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import unpad

    text = text.strip()
    if text.startswith(CIPHER_PREFIX):
        text = text[len(CIPHER_PREFIX):]
    blob = base64.b64decode(text, validate=True)
    if len(blob) <= AES.block_size:
        raise SystemExit("密文长度异常")
    iv, ciphertext = blob[:16], blob[16:]
    plain = unpad(AES.new(key, AES.MODE_CBC, iv).decrypt(ciphertext), AES.block_size)
    return plain.decode("utf-8")


def main():
    args = list(sys.argv[1:])
    raw_key = (os.environ.get("BARK_AES_KEY") or "").strip()
    if "--key" in args:
        i = args.index("--key")
        if i + 1 >= len(args):
            raise SystemExit("--key 后需要密钥")
        raw_key = args[i + 1]
        del args[i:i + 2]
    if not raw_key:
        raise SystemExit("缺少密钥：设置环境变量 BARK_AES_KEY 或传 --key")
    text = " ".join(args).strip() if args else sys.stdin.read().strip()
    if not text:
        raise SystemExit("缺少密文")
    print(decrypt_text(text, aes_key_bytes(raw_key)))


if __name__ == "__main__":
    main()
