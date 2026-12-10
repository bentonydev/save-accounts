#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Salva_TG — Backup de código de login do Telegram
USO PESSOAL: apenas nas SUAS próprias contas.

Rode no Termux:  python bot.py

Fluxo:
  1. Adicionar conta  -> faz login real (número + código + senha 2FA) e salva a sessão
  2. Entrar na conta  -> lista as sessões salvas e espera um NOVO código em tempo real
  3. Remover conta    -> apaga uma conta salva
"""

import os
import re
import json
import asyncio

from telethon import TelegramClient, events
from telethon.sessions import StringSession
from telethon.errors import SessionPasswordNeededError

# ── Config ────────────────────────────────────────────────
# Pegue os seus em https://my.telegram.org  (API development tools)
API_ID = int(os.environ.get("TG_API_ID", "33824825") or "0")
API_HASH = os.environ.get("TG_API_HASH", "43d5da239aca25ee38605a3b1a1b1b83")

# Pastas/arquivos sempre relativos à localização deste script,
# então funciona de qualquer lugar depois de descompactar o .zip.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SESSIONS_DIR = os.path.join(BASE_DIR, "sessions")
DB_FILE = os.path.join(SESSIONS_DIR, "contas.json")

TELEGRAM_SERVICE_ID = 777000        # conta oficial que envia os códigos de login
CODE_RE = re.compile(r"(\d{5,6})")  # códigos de login têm 5–6 dígitos


# ── Checagem inicial ──────────────────────────────────────
def check_config():
    os.makedirs(SESSIONS_DIR, exist_ok=True)
    if not API_ID or not API_HASH:
        print("\n⚠️  Faltou configurar API_ID / API_HASH.")
        print("   Pegue em https://my.telegram.org e rode antes de abrir o bot:")
        print('     export TG_API_ID="seu_api_id"')
        print('     export TG_API_HASH="seu_api_hash"')
        return False
    return True


# ── Persistência ──────────────────────────────────────────
def load_db():
    if not os.path.exists(DB_FILE):
        return {}
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_db(db):
    os.makedirs(SESSIONS_DIR, exist_ok=True)
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2, ensure_ascii=False)
    try:
        os.chmod(DB_FILE, 0o600)  # só o dono lê/escreve
    except Exception:
        pass


# ── 1) Adicionar conta ────────────────────────────────────
async def add_account():
    db = load_db()
    apelido = input("Apelido para a conta (ex: Scil): ").strip()
    if not apelido:
        print("Apelido vazio, cancelado.")
        return
    if apelido in db:
        print("Já existe uma conta com esse apelido.")
        return
    phone = input("Número com DDI (ex: +5511999999999): ").strip()

    client = TelegramClient(StringSession(), API_ID, API_HASH)
    await client.connect()
    try:
        await client.send_code_request(phone)
        code = input("Código que o Telegram acabou de enviar: ").strip()
        try:
            await client.sign_in(phone=phone, code=code)
        except SessionPasswordNeededError:
            pwd = input("Senha da verificação em duas etapas (2FA): ").strip()
            await client.sign_in(password=pwd)

        me = await client.get_me()
        db[apelido] = {
            "phone": phone,
            "session": client.session.save(),
            "user_id": me.id,
            "username": me.username,
        }
        save_db(db)
        print(f"\n✅ Conta '{apelido}' salva ({me.first_name}).")
        print("⚠️  A pasta sessions/ dá acesso TOTAL à conta. Proteja-a e mantenha a 2FA ativa.")
    except Exception as e:
        print(f"\n❌ Erro ao adicionar: {e}")
    finally:
        await client.disconnect()


# ── 2) Entrar na conta / pegar código em tempo real ───────
async def get_code():
    db = load_db()
    if not db:
        print("Nenhuma conta salva ainda. Use a opção 1 primeiro.")
        return

    apelidos = list(db.keys())
    print(f"\n{len(apelidos)} conta(s) salva(s):")
    for i, nome in enumerate(apelidos, 1):
        print(f"{i}. {nome}")

    try:
        idx = int(input("Escolha o número: ").strip()) - 1
        apelido = apelidos[idx]
    except (ValueError, IndexError):
        print("Escolha inválida.")
        return

    conta = db[apelido]
    client = TelegramClient(StringSession(conta["session"]), API_ID, API_HASH)
    await client.connect()

    if not await client.is_user_authorized():
        print("⚠️ A sessão dessa conta expirou ou foi encerrada. Adicione a conta de novo.")
        await client.disconnect()
        return

    print(f"\n🔌 Conectado como '{apelido}'.")

    # Mostra o último código já recebido, se houver
    async for msg in client.iter_messages(TELEGRAM_SERVICE_ID, limit=1):
        m = CODE_RE.search(msg.message or "")
        if m:
            print(f"📩 Último código recebido: {m.group(1)}")

    print("⏳ Aguardando um NOVO código de login em tempo real... (Ctrl+C para voltar)")

    @client.on(events.NewMessage(from_users=TELEGRAM_SERVICE_ID))
    async def handler(event):
        texto = event.message.message or ""
        m = CODE_RE.search(texto)
        if m:
            print(f"\n🔑 NOVO CÓDIGO: {m.group(1)}\n")
        else:
            print(f"\n📩 Mensagem do Telegram: {texto}\n")

    try:
        await client.run_until_disconnected()
    finally:
        await client.disconnect()


# ── 3) Remover conta ──────────────────────────────────────
async def remove_account():
    db = load_db()
    if not db:
        print("Nenhuma conta salva.")
        return
    apelidos = list(db.keys())
    for i, nome in enumerate(apelidos, 1):
        print(f"{i}. {nome}")
    try:
        idx = int(input("Número da conta a remover: ").strip()) - 1
        apelido = apelidos[idx]
    except (ValueError, IndexError):
        print("Escolha inválida.")
        return
    if input(f"Confirmar remoção de '{apelido}'? (s/n): ").strip().lower() == "s":
        del db[apelido]
        save_db(db)
        print(f"🗑️  Conta '{apelido}' removida.")


# ── Menu ──────────────────────────────────────────────────
def menu():
    print("""
==============================
        Salva_TG
   Backup de código Telegram
==============================
1. Adicionar conta
2. Entrar na conta (pegar código)
3. Remover conta
0. Sair
""")
    return input("Opção: ").strip()


async def main():
    if not check_config():
        return
    while True:
        op = menu()
        if op == "1":
            await add_account()
        elif op == "2":
            await get_code()
        elif op == "3":
            await remove_account()
        elif op == "0":
            print("Até mais!")
            break
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nEncerrado.")
