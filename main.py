import os

import asyncio

import logging

import discord

from discord.ext import commands, tasks

from dotenv import load_dotenv

from aiohttp import web



load_dotenv()



# Setup logging

logging.basicConfig(

    level=logging.INFO,

    format='[%(asctime)s] [%(levelname)s] %(name)s: %(message)s',

    datefmt='%Y-%m-%d %H:%M:%S'

)

logger = logging.getLogger('VoiceBot')



GUILD_ID = 1457027521848807475

VOICE_CHANNEL_ID = 1459514351558983922



intents = discord.Intents.default()

intents.guilds = True

intents.voice_states = True



bot = commands.Bot(command_prefix="!", intents=intents)

is_connecting = False



# --- TẠO DỊCH VỤ WEB GIỮ RENDER ONLINE ---

async def handle_ping(request):

    return web.Response(text="Bot Cloud is Alive 24/7!")



async def start_web_server():

    app = web.Application()

    app.router.add_get('/', handle_ping)

    app.router.add_get('/health', handle_ping)

    runner = web.AppRunner(app)

    await runner.setup()

    port = int(os.getenv("PORT", 8080))

    site = web.TCPSite(runner, '0.0.0.0', port)

    await site.start()

    logger.info(f"🌐 Web Server đã chạy tại cổng: {port}")



# --- PHẦN CONNECT VOICE DISCORD ---

async def connect_voice():

    global is_connecting

    if is_connecting:

        return



    guild = bot.get_guild(GUILD_ID)

    if not guild:

        return



    channel = guild.get_channel(VOICE_CHANNEL_ID)

    if not channel:

        return



    voice_client = guild.voice_client



    if voice_client and voice_client.is_connected() and voice_client.channel.id == VOICE_CHANNEL_ID:

        return



    is_connecting = True

    try:

        if voice_client:

            await voice_client.disconnect(force=True)

            await asyncio.sleep(1)



        logger.info(f"🔄 Đang kết nối vào Voice Channel: '{channel.name}'...")

        await channel.connect(reconnect=True, self_deaf=True)

        logger.info(f"✅ Đã tham gia thành công Voice Channel '{channel.name}'!")



    except Exception as e:

        logger.error(f"❌ Lỗi khi xử lý Voice: {e}")

    finally:

        is_connecting = False



@bot.event

async def on_ready():

    logger.info(f"🤖 Bot đã khởi động thành công! Tên bot: {bot.user}")

    await start_web_server()

    await connect_voice()

    

    if not keep_voice_alive.is_running():

        keep_voice_alive.start()



@bot.event

async def on_voice_state_update(member, before, after):

    if member.id == bot.user.id:

        if after.channel is None:

            await asyncio.sleep(3)

            await connect_voice()

        elif after.channel.id != VOICE_CHANNEL_ID:

            await asyncio.sleep(2)

            await connect_voice()



@tasks.loop(seconds=120)

async def keep_voice_alive():

    await connect_voice()



@keep_voice_alive.before_loop

async def before_keep_voice_alive():

    await bot.wait_until_ready()



if __name__ == "__main__":

    TOKEN = os.getenv("TOKEN") or os.getenv("DISCORD_TOKEN")

    if not TOKEN:

        logger.error("❌ Chưa nhận được Token!")

    else:

        bot.run(TOKEN) 

