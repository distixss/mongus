# bibliotecas
import dotenv

from typing import Literal

import asyncio
import shlex

import discord
from discord.ext import commands

from yt_dlp.utils import PagedList

from mongus import constants, extract, queues, utils

# arruma as permissões do bot
intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

# setup dos comandos
bot = commands.Bot(command_prefix='.', intents=intents, help_command=None, case_insensitive=True)

# variáveis
stop_requested = False
looping = False
working = False
volume = 1

# função que acontece no startup do bot
@bot.event
async def on_ready():
    print(str(bot.user) + ' is online!')


# comando help
@bot.command(name='help', aliases=['h', 'socorro', 'ajuda', 'comandos'])
async def help(ctx : commands.Context):
    await ctx.send('```'
                   'loop (lp)\n'
                   'status (list)\n'
                   'skip (sk)\n'
                   'stop (st)\n'
                   'slowplay (splay, sp)\n'
                   'play (pl, p)\n'
                   'volume (vol, vl)\n'
                   'help (socorro, ajuda, comandos, h)'
                   '```',
                   reference = ctx.message
                   )


# comando loop
@bot.command(name='loop', aliases=['lp'])
async def loop(ctx : commands.Context):
    global looping
    
    if looping:
        await ctx.send('loop: **desativado**', reference=ctx.message)
        looping = False
    else:
        await ctx.send('loop: **ativado**', reference=ctx.message)
        looping = True        


# comando list
@bot.command(name='status', aliases=['list'])
async def status(ctx : commands.Context):
    guild = ctx.guild

    if not guild:
        return

    queue = queues.get(guild.id)

    if looping:
        text = '```LOOP: ✔︎'
    else:
        text = '```LOOP: ✖'

    text += '  |  VOLUME: ' + str(float(volume * 10)) + '\n\n'

    if not queue:
        await ctx.send('nada está tocando!', reference=ctx.message)
        return

    for index, playable in enumerate(queue):
        text += str(index + 1) + '. ' + playable['title'] + '\n'

    await ctx.send(text + '```', reference=ctx.message)


# comando pause
@bot.command(name='pause', aliases=['ps'])
async def pause(ctx : commands.Context):
    voice_client = ctx.voice_client

    # Check if the bot is in a voice channel
    if not isinstance(voice_client, discord.VoiceClient):
        await ctx.send('nada pra pausar!', reference=ctx.message)
        return

    # Check if something is playing
    if voice_client.is_playing():
        await ctx.send('pausei', reference=ctx.message)
        voice_client.pause()
    elif voice_client.is_paused():
        await ctx.send('despausei', reference=ctx.message)
        voice_client.resume()


# comando volume
@bot.command(name='vol', aliases=['volume', 'vl'])
async def vol(ctx : commands.Context, *, query : str | None = None):
    global volume

    # caso nenhum número tenha sido especificado
    if not query:
        await ctx.send('volume atual: **' + utils.to_text(volume * 10) + '**', reference=ctx.message)

        return

    voice_client = ctx.voice_client
    number = utils.is_float(query)
    
    # caso o número especificado seja inválido
    if not number:
        await ctx.send('número inválido!', reference=ctx.message)
        return

    # limita o numero dentre 0 e 10
    number = utils.clamp(number, 0, 10)

    # caso não possa mudar o volume por algum motivo
    if isinstance(voice_client, discord.VoiceClient) and not isinstance(voice_client.source, discord.player.PCMVolumeTransformer):
        await ctx.send('não posso mudar o volume agora!', reference=ctx.message)
        return
    
    await ctx.send('mudei o volume para: **' + utils.to_text(number) + '**', reference=ctx.message)

    # caso esteja tocando algo agora muda o volume do que está tocando
    if isinstance(voice_client, discord.VoiceClient) and isinstance(voice_client.source, discord.player.PCMVolumeTransformer):
        voice_client.source.volume = number / 10

    volume = number / 10


# comando skip
@bot.command(name='skip', aliases=['sk'])
async def skip(ctx : commands.Context, *, query : str | None = None):
    global looping

    voice_client = ctx.voice_client
    guild = ctx.guild

    if not guild or not isinstance(voice_client, discord.VoiceClient):
        await ctx.send('nada pra pular', reference=ctx.message)
        return

    queue = queues.get(guild.id)

    if not queue:
        await ctx.send('nada pra pular', reference=ctx.message)
        return

    to_skip = 1

    if query:
        number = utils.is_float(query)

        if number and number >= 1:
            to_skip = min(len(queue), int(number))
            
    if len(queue) > to_skip:
        if to_skip == 1:
            await ctx.send('pulei **' + queue[0]['title'] + '**\nagora tocando: **' + queue[to_skip]['title'] + '**', reference=ctx.message)
        else:
            await ctx.send('pulei **' + str(to_skip) + '** videos\nagora tocando: **' + queue[to_skip]['title'] + '**', reference=ctx.message)
    else:
        if to_skip == 1:
            await ctx.send('pulei **' + queue[0]['title'] + '**', reference=ctx.message)
        else:
            await ctx.send('pulei **' + str(to_skip) + '** videos', reference=ctx.message)

    if looping:
        queues.rotate(guild.id, -to_skip + 1)
    else:
        for _ in range(1, to_skip):
            queues.popleft(guild.id)

    voice_client.stop()


# comando stop
@bot.command(name='stop', aliases=['st'])
async def stop(ctx : commands.Context):
    global stop_requested

    voice_client = ctx.voice_client
    guild = ctx.guild
    
    if isinstance(voice_client, discord.VoiceClient) and guild:
        await ctx.send('parei', reference=ctx.message)
        
        queues.set(guild.id)
        voice_client.stop()
    elif extract.is_downloading() and guild:
        await ctx.send('parei', reference=ctx.message)

        extract.stop_downloads()
        queues.set(guild.id)
    else:
        await ctx.send('nada pra parar', reference=ctx.message)
        return

    stop_requested = True


# comando slowplay
@bot.command(name='slowplay', aliases=['sp', 'splay'])
async def slowplay(ctx : commands.Context, *, query : str):
    global working

    if working:
        await ctx.send('calma ai!', reference=ctx.message, delete_after=5)
        return
    else:
        working = True

    try:
        await process_play('local', ctx, query)
    except Exception as message:
        await ctx.send('erro tocando: **' + query + '**')
        print(message)

    working = False


# comando play
@bot.command(name='play', aliases=['p', 'pl'])
async def play(ctx : commands.Context, *, query : str):
    global working

    if working:
        await ctx.send('calma ai!', reference=ctx.message, delete_after=5)
        return
    else:
        working = True

    try:
        await process_play('stream', ctx, query)
    except Exception as message:
        await ctx.send('erro tocando: **' + query + '**')
        print(message)
    
    working = False


# caso algum comando der erro
@bot.event
async def on_command_error(ctx : commands.Context, error):
    if not ctx.prefix:
        return

    if not ctx.command:
        # se o erro é porque o comando não foi achado
        await ctx.send('não achei esse comando! (use `.help` para ver os comandos)', reference = ctx.message)
    elif isinstance(error, commands.MissingRequiredArgument):
        # se o erro é porque ta faltando argumentos
        await ctx.send('use assim: `' + ctx.prefix + ctx.command.name + ' ' + ctx.command.signature + '`', reference = ctx.message)
    else:
        # se o erro é qualquer outra coisa
        raise error
    

# função que é chamada um pouco antes de qualquer comando ser usado
@bot.before_invoke
async def before_invoke(ctx : commands.Context):
    if not ctx.guild:
        return

    # registra o servidor em 'queues.py' aoende a fila de musicas é armazenada caso já não esteja
    if not queues.get(ctx.guild.id):
        queues.set(ctx.guild.id)


# função quando um dos dois comandos de tocar musica foram usados
async def process_play(type : Literal['local', 'stream'], ctx : commands.Context, query : str):
    global stop_requested

    stop_requested = False

    if not ctx.guild or not isinstance(ctx.author, discord.Member):
        return

    # reseta a lista de musicas e limpa os downloads caso o bot não esteja numa call já
    if not ctx.guild.voice_client:
        queues.set(ctx.guild.id)
        utils.clear_downloads()
    
    # verifica que a pessoa mandando o comando está em um canal de voz
    if ctx.author.voice and ctx.author.voice.channel:
        voice_channel = ctx.author.voice.channel
    else:
        await ctx.send('você não está em uma call!')
        return
    
    if type == 'local':
        ydl_options = constants.download_ydl
    elif type == 'stream':
        ydl_options = constants.extract_ydl_url

    # tenta baixar o 'query' como link
    await ctx.send('tentando baixar: **' + query + '**', reference=ctx.message, suppress_embeds=True)
    info = await extract.try_url(query, ydl_options, ctx)

    # testa se o 'query' é um link valido
    if info:
        entries = info.get('entries')

        # testa se a 'info' extraida é uma playlist ou um video só
        if isinstance(entries, list):
            # loopa por todos os videos
            for entry in entries:
                # tenta extrair as informações desse video
                info = await extract.try_url(entry.get('url') or '', ydl_options, ctx)

                # caso alguem tenha tentado parar o bot
                if stop_requested:
                    return

                title = entry.get('title') or 'Untitled'

                # verifica se esse video é valido
                if info:
                    await ctx.send('colocando na lista: **' + title + '**')

                    # caso alguem tenha tentado parar o bot
                    if stop_requested:
                        return

                    queue = queues.append(ctx.guild.id, queues.to_playable(type, info))
                    
                    # caso esse seja o primeiro video adicionado começa a tocar
                    if len(queue) == 1:
                        await play_queue(ctx.guild, voice_channel)
                else:
                    await ctx.send('falha ao tocar: **' + title + '**')
        else:
            title = info.get('title') or 'Untitled'

            queue = queues.append(ctx.guild.id, queues.to_playable(type, info))
            
            await ctx.send('colocando na lista: **' + title + '**')

            # caso esse seja o primeiro video adicionado começa a tocar
            if len(queue) == 1:
                await play_queue(ctx.guild, voice_channel)
    else:
        await ctx.send('procurando no youtube...')

        # tenta procurar por videos no youtube com a variavel 'query'
        info = await extract.try_query(query)
        entries = info.get('entries')

        # se não achar nenhum video
        if not entries or isinstance(entries, PagedList):
            await ctx.send('não achei nada')
            return
        
        # loopa por todos os videos
        for entry in entries:
            # tenta extrair as informações desse video
            info = await extract.try_url(entry.get('url') or '', ydl_options, ctx)

            # caso alguem tenha tentado parar o bot
            if stop_requested:
                return

            title = entry.get('title') or 'Untitled'

            # verifica se esse video é valido
            if info:
                await ctx.send('colocando na lista: **' + title + '**')

                # caso alguem tenha tentado parar o bot
                if stop_requested:
                    return

                queue = queues.append(ctx.guild.id, queues.to_playable(type, info))

                # caso esse seja o primeiro video adicionado começa a tocar
                if len(queue) == 1:
                    await play_queue(ctx.guild, voice_channel)

                break
            else:
                await ctx.send('falha ao tocar: **' + title + '**')


# função que começa a tocar uma fila de musicas
async def play_queue(guild : discord.Guild, voice_channel : discord.channel.VoiceChannel | discord.channel.StageChannel):
    global volume

    voice_client = guild.voice_client
    queue = queues.get(guild.id)

    if not voice_client or not isinstance(voice_client, discord.VoiceClient):
        # entra na call caso não esteja
        voice_client = await voice_channel.connect()
    elif voice_client.channel != voice_channel:
        # muda pra call de quem mandou o comando caso esteja em outra call
        await voice_client.move_to(voice_channel)

    if not queue:
        await voice_client.disconnect()
        return
    
    info = queue[0]

    if info['type'] == 'local':
        before_options = constants.ffmpeg_local_options['before_options']
        options = constants.ffmpeg_local_options['options']
    else:
        before_options = constants.ffmpeg_stream_options['before_options']
        options = constants.ffmpeg_stream_options['options']
        headers = info.get('headers')

        if headers:
            before_options += shlex.quote(headers)

    def after_playing(error : Exception | None):
        global looping
        
        if error:
            raise error

        if queues.get(guild.id):
            if looping:
                queues.rotate(guild.id, -1)
            else:
                queues.popleft(guild.id)
        
        asyncio.run_coroutine_threadsafe(play_queue(guild, voice_channel), bot.loop)

    ffmpeg_log = open('.temp/ffmpeg.log', 'wb')

    voice_client.play(
        discord.PCMVolumeTransformer(
            discord.FFmpegPCMAudio(
                source = info['path'],
                before_options = before_options,
                options = options,
                executable = 'ffmpeg',
                stderr = ffmpeg_log,
            ),

            volume = volume
        ),

        after = after_playing
    )


try:
    bot.run(dotenv.get_key('.env', 'TOKEN') or '')
finally:
    # quando o bot é desligado limpa queues.json
    utils.dump_json('queues')

    # limpa .downloads também
    utils.clear_downloads()