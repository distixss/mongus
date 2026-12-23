# bibliotecas
import dotenv

import asyncio

import discord
from discord.ext import commands

from yt_dlp.utils import PagedList

from mongus import extract
from mongus import queues
from mongus import utils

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
    if not ctx.guild or not isinstance(ctx.author, discord.Member):
        return
    
    # verifica que a pessoa mandando o comando está em um canal de voz
    if ctx.author.voice and ctx.author.voice.channel:
        voice_channel = ctx.author.voice.channel
        voice_client = ctx.guild.voice_client
    else:
        await ctx.send('você não está em uma call!')
        return
    
    if not voice_client or not isinstance(voice_client, discord.VoiceClient):
        # entra na call caso não esteja
        voice_client = await voice_channel.connect()
    elif voice_client.channel != voice_channel:
        # muda pra call de quem mandou o comando caso esteja em outra call
        await voice_client.move_to(voice_channel)
        
    # tenta baixar o 'query' como link 
    info = extract.try_url(query)

    # testa se o 'query' é um link valido
    if info:
        entries = info.get('entries')

        # testa se a 'info' extraida é uma playlist ou um video só
        if isinstance(entries, list):
            await extract.extract_entries(ctx, entries, len(entries))
        else:
            await queues.append_queue(ctx, info)
    else:
        # tenta procurar por videos no youtube com a variavel 'query'
        info = extract.try_query(query)
        entries = info.get('entries')

        # se não achar nenhum video
        if not entries or isinstance(entries, PagedList):
            await ctx.send('não achei nada!')
            return
        
        await extract.extract_entries(ctx, entries, 1)

    if queues.get_queue(ctx.guild.id):
        asyncio.run_coroutine_threadsafe(queues.start_playing(ctx.guild.id, voice_client), bot.loop)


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
@bot.before_invoke
async def before_invoke(ctx : commands.Context):
    if not ctx.guild:
        return

    # registra o servidor em 'queues.py' aoende a fila de musicas é armazenada caso já não esteja
    if not queues.get_queue(ctx.guild.id):
        queues.set_queue(ctx.guild.id, queues.Queue())


try:
    bot.run(dotenv.get_key('.env', 'TOKEN') or '')
finally:
    # quando o bot é desligado limpa queues.json
    utils.dump_json('queues')