import asyncio
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch


class MessageTests(unittest.TestCase):
    def setUp(self):
        self.calls = []

        async def invalid(message):
            self.calls.append('invalid')

        async def help_command(message):
            self.calls.append('help')

        handler = SimpleNamespace(client=SimpleNamespace(event=lambda fn: fn))
        commands = SimpleNamespace(func_dict={'help': help_command}, invalid_command=invalid)
        bot = SimpleNamespace(handler=handler, commands=commands)
        with patch.dict(sys.modules, {'bot': bot, 'bot.handler': handler, 'bot.commands': commands}):
            import discordBot
        discordBot.DEBUG = False
        self.on_message = discordBot.on_message
        self.loop = asyncio.new_event_loop()
        self.addCleanup(self.loop.close)

    def send(self, text):
        message = SimpleNamespace(author=SimpleNamespace(bot=False), content=text)
        self.loop.run_until_complete(self.on_message(message))

    def test_ignore_exclamation_marks(self):
        for text in ('!', '!  ', '!!!', '! some text'):
            self.send(text)
        self.assertEqual(self.calls, [])

    def test_nonempty_commands(self):
        self.send('!HELP')
        self.send('!unknown')
        self.assertEqual(self.calls, ['help', 'invalid'])
