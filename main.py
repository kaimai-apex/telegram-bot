from __future__ import annotations

import asyncio
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError

from spell_utils import SpellTool


@dataclass
class AppConfig:
    api_id: int
    api_hash: str
    session_name: str


def load_config() -> AppConfig:
    env_path = Path(__file__).resolve().with_name(".env")
    load_dotenv(dotenv_path=env_path, override=True)
    api_id_raw = os.getenv("API_ID")
    api_hash = os.getenv("API_HASH")
    session_name = os.getenv("SESSION_NAME", "desktop_user_session")

    if not api_id_raw or not api_hash:
        raise ValueError("Missing API_ID or API_HASH. Add them to your .env file.")

    return AppConfig(api_id=int(api_id_raw), api_hash=api_hash, session_name=session_name)


async def authenticate(client: TelegramClient) -> None:
    await client.connect()
    if await client.is_user_authorized():
        return

    phone = input("Enter your phone number with country code (e.g. +15551234567): ").strip()
    await client.send_code_request(phone)
    code = input("Enter the login code from Telegram: ").strip()

    try:
        await client.sign_in(phone=phone, code=code)
    except SessionPasswordNeededError:
        password = input("2FA password enabled. Enter your password: ").strip()
        await client.sign_in(password=password)


def print_help() -> None:
    print(
        "\nCommands:\n"
        "  /spell <chat> | <message>   Spell-check then send to <chat>\n"
        "  /send  <chat> | <message>   Send without spell-check\n"
        "  /quit                       Exit the app\n"
    )


async def run_loop(client: TelegramClient) -> None:
    spell_tool = SpellTool()
    print_help()

    while True:
        raw = input("\n> ").strip()
        if not raw:
            continue

        if raw == "/quit":
            print("Bye.")
            break

        if raw.startswith("/spell "):
            payload = raw[len("/spell ") :]
            if "|" not in payload:
                print("Format: /spell <chat> | <message>")
                continue
            chat, message = [part.strip() for part in payload.split("|", 1)]
            result = spell_tool.correct_text(message)

            print("\nOriginal :", result.original)
            print("Corrected:", result.corrected)

            confirm = input("Send corrected message? (y/N): ").strip().lower()
            if confirm == "y":
                await client.send_message(chat, result.corrected)
                print("Sent.")
            else:
                print("Skipped.")
            continue

        if raw.startswith("/send "):
            payload = raw[len("/send ") :]
            if "|" not in payload:
                print("Format: /send <chat> | <message>")
                continue
            chat, message = [part.strip() for part in payload.split("|", 1)]
            await client.send_message(chat, message)
            print("Sent.")
            continue

        print("Unknown command.")
        print_help()


async def main() -> None:
    config = load_config()
    client = TelegramClient(config.session_name, config.api_id, config.api_hash)
    await authenticate(client)

    try:
        await run_loop(client)
    finally:
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
