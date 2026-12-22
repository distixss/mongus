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
async def help(ctx : commands.Context):
    await ctx.send('morra')


# comando play
@bot.command(name='play', aliases=['p', 'tocar'])
async def play(ctx : commands.Context, *, query : str):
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


# comando pra mandar um gif aleatorio
@bot.command(name='gif', aliases=['g', 'gifs'])
async def gif(ctx : commands.Context): 
    await ctx.send(random.choice(utils.read_json('gifs')))


# comando pra enviar um gif novo (so pra admins)
@bot.command(name='addgif', aliases=['agif'])
async def addgif(ctx : commands.Context, *, query : str):
    perms = ctx.author.guild_permissions

    if not perms.administrator:
        await ctx.send('você não tem permissão!')
        return
    
    read = utils.read_json('gifs')
    read.append(query)

    utils.dump_json('gifs', read)
    await ctx.send('adicionado!')


# caso algum comando der erro
@bot.event
async def on_command_error(ctx : commands.Context, error):
    
    if isinstance(error, commands.MissingRequiredArgument):
        # se o erro é porque ta faltando argumentos
        await ctx.send('use assim: `' + ctx.prefix + ctx.command.name + ' ' + ctx.command.signature + '`')
    else:
        # se o erro é qualquer outra coisa
        raise error
    

bot.run(dotenv.get_key('.env', 'TOKEN'))