# bibliotecas
import utils

import dotenv

from typing import cast

from yt_dlp.utils import PagedList

import discord
from discord.ext import commands

# arruma as permissões do bot
intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

# setup dos comandos
bot = commands.Bot(command_prefix='.', intents=intents, help_command=None, case_insensitive=True)

# função que acontece no startup do bot
@bot.event
async def on_ready():
    print(str(bot.user) + ' está online!')


# comando help
@bot.command(name='help', aliases=['h', 'socorro', 'ajuda', 'comandos'])
async def help(ctx : commands.Context):
    await ctx.send('morra')


# comando play
@bot.command(name='play', aliases=['p', 'tocar'])
async def play(ctx : commands.Context, *, query : str):
    # tenta baixar o "query" como link 
    info = utils.try_url(query)

    # testa se o "query" é um link valido
    if info:
        entries = info.get('entries')

        # testa se a "info" extraida é uma playlist ou um video só
        if isinstance(entries, list):
            await utils.extract_entries(ctx, entries, len(entries))
        else:
            await utils.add_queue(ctx, info)
    else:
        # tenta procurar por videos no youtube com a variavel "query"
        info = utils.try_query(query)
        entries = info.get('entries')

        # se não achar nenhum video
        if not entries or isinstance(entries, PagedList):
            await ctx.send('não achei nada!')
            return
        
        await utils.extract_entries(ctx, entries, 1)


# caso algum comando der erro
@bot.event
async def on_command_error(ctx : commands.Context, error):
    if isinstance(error, commands.MissingRequiredArgument):
        # se o erro é porque ta faltando argumentos
        await ctx.send('use assim: `' + cast(str, ctx.prefix) + cast(commands.Command, ctx.command).name + ' ' + cast(commands.Command, ctx.command).signature + '`')
    else:
        # se o erro é qualquer outra coisa
        raise error
    

# função que é chamada um pouco antes de qualquer função de comando executar 
@bot.before_invoke
async def before_invoke(ctx : commands.Context):
    queues = utils.read_json('queues', {})
    id = str(cast(discord.Guild, ctx.guild).id)
    
    if not id in queues:
        queues[id] = []
        utils.dump_json('queues', queues)


bot.run(dotenv.get_key('.env', 'TOKEN') or '')