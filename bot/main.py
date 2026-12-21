# bibliotecas
import utils

import dotenv

import random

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
@bot.command(name='help', aliases=['h', 'socorro', 'ajuda', 'comandos'] )
async def help(ctx):
    await ctx.send('morra')


# comando play
@bot.command(name='play', aliases=['p', 'tocar', 'escutar'])
async def play(ctx, *, query : str):
    # tenta baixar o "query" como link 
    info = utils.try_url(query)
    utils.dump_json('info', info)

    # testa se o "query" é um link valido
    if info:
        # testa se a "info" extraida é uma lista de videos ou um video só
        if info.get('entries'):
            # loopa por todos os videos extraidos
            for entry in info.get('entries'):
                info = utils.try_url(entry.get('url'))

                # verifica se esse video na lista é valido
                if info:
                    await ctx.send('tocando: ' + info.get('title') + ' ' + ' de: ' + info.get('channel'))
                    await ctx.send('[link](' + info.get('url') + ')')
                else:
                    await ctx.send('falha ao colocar: ' + entry.get('title'))  
        else:

            await ctx.send('tocando: ' + info.get('title') + ' ' + ' de: ' + info.get('channel'))
            await ctx.send('[link](' + info.get('url') + ')')
    else:
        # tenta procurar por videos com a variavel "query" (como se tivesse pesquisando no youtube)
        info = utils.try_query(query)
        utils.dump_json('info', info)

        # se não achar nenhum video / não conseguir extrair retorna a função 
        if not info:
            await ctx.send('falha ao colocar: "' + query + '"')    
            return

        await ctx.send('tocando: ' + info.get('title') + ' ' + ' de: ' + info.get('channel'))
        await ctx.send('[link](' + info.get('url') + ')')

    # comando Flavio
@bot.command(name='flavio', aliases=['f'])
async def flavio(ctx) :
    await ctx.send('Uma lenda que já se foi... :sob:')

    # comando Ravi
@bot.command(name='Ravi', aliases=['r'])
async def Ravi(ctx) :
    await ctx.send('o criador de tudo.')

    # comando Patinho
@bot.command(name='patinho', aliases=['opatinho'])
async def patinho(ctx) :
    await ctx.send('o patinho :sob: :duck: ')

    # comando pra mandar um gif aleatorio
@bot.command(name='gif', aliases=['g', 'gifs'])
async def gif(ctx) : 
    await ctx.send(random.choice(utils.read_json('gifs')))

  # comando pra enviar um gif novo
@bot.command(name='addgif')
async def gif(ctx, * , query : str) :
    read = utils.read_json('gifs')
    read.append(query)
    utils.dump_json('gifs', read)
    await ctx.send('adicionado!')

bot.run(dotenv.get_key('.env', 'TOKEN'))