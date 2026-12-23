# bibliotecas
import dotenv

from yt_dlp.utils import PagedList

import discord
from discord.ext import commands

import _functions as functions
import _utils as utils
import _queues as queues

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
    info = functions.try_url(query)

    # testa se o "query" é um link valido
    if info:
        entries = info.get('entries')

        # testa se a "info" extraida é uma playlist ou um video só
        if isinstance(entries, list):
            await functions.extract_entries(ctx, entries, len(entries))
        else:
            await functions.add_queue(ctx, info)
    else:
        # tenta procurar por videos no youtube com a variavel "query"
        info = functions.try_query(query)
        entries = info.get('entries')

        # se não achar nenhum video
        if not entries or isinstance(entries, PagedList):
            await ctx.send('não achei nada!')
            return
        
        await functions.extract_entries(ctx, entries, 1)


# caso algum comando der erro
@bot.event
async def on_command_error(ctx : commands.Context, error):
    if not ctx.command or not ctx.prefix:
        return

    if isinstance(error, commands.MissingRequiredArgument):
        # se o erro é porque ta faltando argumentos
        await ctx.send('use assim: `' + ctx.prefix + ctx.command.name + ' ' + ctx.command.signature + '`')
    else:
        # se o erro é qualquer outra coisa
        raise error
    

# função que é chamada um pouco antes de qualquer comando ser usado
# registra o servidor em _queues aoende a fila de musicas é armazenada
@bot.before_invoke
async def before_invoke(ctx : commands.Context):
    if not ctx.guild:
        return
    
    if not queues.get_queue(ctx.guild.id):
        queues.add_queue(ctx.guild.id)


try:
    bot.run(dotenv.get_key('.env', 'TOKEN') or '')
finally:
    # quando o bot é desligado limpa queues.json
    utils.dump_json('queues', {})