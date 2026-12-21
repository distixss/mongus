# bibliotecas
import json
import os

import dotenv

import utils

import discord
from discord.ext import commands

# pega o token do bot
dotenv.load_dotenv(override=True)
TOKEN = os.getenv('TOKEN')

print("TOKEN IS " + TOKEN)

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
    await ctx.send('comando de ajuda')

# comando play
@bot.command(name='play', aliases=['p', 'tocar', 'escutar'])
async def play(ctx, *, query : str):
    # tenta baixar o "query" como link 
    info = utils.try_url(query)
    json.dump(info, open('temp/info.json', 'w'), indent=1)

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
        json.dump(info, open('temp/info.json', 'w'), indent=1)

        # se não achar nenhum video / não conseguir extrair retorna a função 
        if not info:
            await ctx.send('falha ao colocar: "' + query + '"')    
            return

        await ctx.send('tocando: ' + info.get('title') + ' ' + ' de: ' + info.get('channel'))
        await ctx.send('[link](' + info.get('url') + ')')
    
    
# Run the bot
bot.run(TOKEN)