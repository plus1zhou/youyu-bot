import discord
from discord.ext import commands, tasks
import os
import logging
import asyncio
import random
import json
from datetime import datetime, timedelta
import openai

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# OpenAI 配置
openai.api_key = os.getenv("OPENAI_API_KEY")

# 数据存储（简单的内存存储）
user_data = {}
card_collection = {}
checkin_data = {}
affinity_data = {}  # 亲密度数据
daily_stats = {}    # 每日统计数据
work_simulation = {}  # 打工模拟数据

# Discord bot 配置
intents = discord.Intents.default()
intents.message_content = True  # 必须开启以读取消息内容
intents.guilds = True
intents.guild_messages = True

# 创建 Bot 实例
bot = commands.Bot(
    command_prefix="!",
    intents=intents,
    help_command=None  # 禁用默认帮助命令
)

# 启动事件
@bot.event
async def on_ready():
    """当 bot 成功连接到 Discord 时触发"""
    logger.info(f"✅ 我的名字是『我的小狗有余』！Logged in as {bot.user}")
    logger.info(f"Bot ID: {bot.user.id if bot.user else 'Unknown'}")
    logger.info(f"Connected to {len(bot.guilds)} servers")
    
    # 设置 bot 状态
    try:
        await bot.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name="观察人类活动👀"
            ),
            status=discord.Status.online
        )
        logger.info("Bot status set successfully")
        
        # 启动定时任务
        if not daily_weather_broadcast.is_running():
            daily_weather_broadcast.start()
            logger.info("Daily weather broadcast task started")
    except Exception as e:
        logger.error(f"Failed to set bot status: {e}")

# 错误处理
@bot.event
async def on_error(event, *args, **kwargs):
    """处理 Discord 事件错误"""
    logger.error(f"An error occurred in event {event}", exc_info=True)

@bot.event
async def on_command_error(ctx, error):
    """处理命令错误"""
    if isinstance(error, commands.CommandNotFound):
        await ctx.send("汪？我不知道这个命令呢 🤔 试试说 `!help` 看看我能做什么！")
    elif isinstance(error, commands.MissingPermissions):
        await ctx.send("汪汪！我没有权限做这件事 😢")
    else:
        logger.error(f"Command error: {error}", exc_info=True)
        await ctx.send("汪！出了点小问题，让我的主人检查一下 🐕‍🦺")

# 简单对话（回应关键词）
@bot.event
async def on_message(message):
    """处理收到的消息"""
    # 忽略 bot 自己的消息
    if message.author == bot.user:
        return
    
    # 忽略其他 bot 的消息
    if message.author.bot:
        return
    
    try:
        # 判断关键字
        msg = message.content.lower().strip()
        
        # 检查是否 @ 了机器人 - 增加亲密度
        if bot.user and bot.user.mentioned_in(message):
            logger.info(f"Bot mentioned by {message.author}, increasing affinity")
            await increase_affinity(message.author.id, message.channel)
        elif bot.user and str(bot.user.id) in message.content:
            # 也检查是否直接提到了机器人ID
            logger.info(f"Bot ID found in message by {message.author}, increasing affinity")
            await increase_affinity(message.author.id, message.channel)
        
        # 特殊关键词触发响应
        if "草" in msg and len(msg.strip()) <= 3:
            await message.channel.send("汪草！🐶")
            return
        elif "？？？" in msg or "???" in msg:
            await message.channel.send("我也想知道！🤔🐕")
            return
        elif "我不行了" in msg or "不行了" in msg:
            await message.channel.send("汪汪！主人你怎么了？我来舔舔你！👅💕")
            return
        elif "摸摸" in msg or "摸头" in msg:
            await message.channel.send("嗯嗯～好舒服！继续摸摸～ 🐶💕")
            return
        elif "奖励" in msg or "小鱼干" in msg:
            await message.channel.send("汪汪汪！我要我要！🐟✨")
            return
        
        # 问候语响应
        elif any(keyword in msg for keyword in ["你好", "hi", "hello", "有余"]):
            responses = [
                "汪！我是你的贴心小狗有余🐶 有什么我可以帮忙的吗？",
                "汪汪！小狗有余来啦～ 今天过得怎么样？🐕",
                "嗯嗯！有余在这里！需要我陪你吗？🐶✨"
            ]
            await message.channel.send(random.choice(responses))
        
        # 晚安响应
        elif any(keyword in msg for keyword in ["晚安", "睡觉", "good night", "sleep"]):
            responses = [
                "晚安喔～希望你梦到好多狗狗和甜甜的东西！💤🐶",
                "汪～做个好梦！我会在梦里保护你的！🌙✨",
                "晚安主人！记得盖好被子哦～🛌💕"
            ]
            await message.channel.send(random.choice(responses))
        
        # 干饭响应
        elif any(keyword in msg for keyword in ["干饭", "吃饭", "食物", "饿", "hungry", "food", "eat"]):
            responses = [
                "汪！我也想吃！🍖 记得多吃点、别只给我看！",
                "干饭时间！🍚 有我的份吗？我可以坐下等着！🐕",
                "汪汪！闻到香香的味道了～ 分我一口嘛！😋🐶"
            ]
            await message.channel.send(random.choice(responses))
        
        # 夸奖响应
        elif any(keyword in msg for keyword in ["好狗", "乖狗", "可爱", "棒", "good dog", "cute"]):
            responses = [
                "汪汪！谢谢夸奖～ 我是最棒的小狗！🐶💕",
                "嘿嘿～ 被夸了好开心！尾巴都要摇断了！🐕‍🦺✨",
                "汪！我会继续努力做个好狗狗的！😊🐾"
            ]
            await message.channel.send(random.choice(responses))
        
        # 伤心/安慰响应
        elif any(keyword in msg for keyword in ["难过", "伤心", "哭", "sad", "cry", "upset"]):
            responses = [
                "不要难过嘛～ 小狗有余陪着你！🐶💕",
                "汪汪... 来，让我舔舔你的手，会好起来的！👅✨",
                "主人别哭～ 有什么烦恼告诉我好吗？🐕‍🦺💙"
            ]
            await message.channel.send(random.choice(responses))
        
        # 游戏/玩耍响应
        elif any(keyword in msg for keyword in ["玩", "游戏", "play", "game", "fun"]):
            responses = [
                "汪汪！我最喜欢玩了！我们玩什么？🎾🐶",
                "玩耍时间！扔个球给我接好不好？🏐✨",
                "嘿嘿～ 小狗最爱和主人一起玩啦！🐕‍🦺🎮"
            ]
            await message.channel.send(random.choice(responses))
        
        # 随机心情响应（3%概率，降低触发率）
        elif random.random() < 0.03 and len(msg) > 5:  # 避免对短消息响应
            mood_info = get_mood_by_time()
            mood_response = random.choice(mood_info["responses"])
            # 添加当前心情状态
            current_mood = f"（当前心情：{mood_info['mood']}{mood_info['emoji']}）"
            await message.channel.send(mood_response + "\n" + current_mood)
        
        logger.info(f"Processed message from {message.author}: {message.content[:50]}...")
        
    except Exception as e:
        logger.error(f"Error processing message: {e}", exc_info=True)
    
    # 处理命令（必须在最后）
    await bot.process_commands(message)

# 基础命令
@bot.command(name="帮助", aliases=["help", "h"])
async def help_command(ctx):
    """显示帮助信息"""
    embed = discord.Embed(
        title="🐶 小狗有余的帮助菜单",
        description="汪汪！这些是我会的技能～",
        color=0xFFD700
    )
    
    embed.add_field(
        name="💬 聊天关键词",
        value="• 你好/hi - 和我打招呼\n• 晚安 - 我会祝你好梦\n• 干饭 - 一起讨论美食\n• 好狗/可爱 - 夸夸我！",
        inline=False
    )
    
    embed.add_field(
        name="🤖 AI功能",
        value="• `!对话 [消息]` - 与AI小狗聊天\n• `!心情` - 查看当前心情状态",
        inline=False
    )
    
    embed.add_field(
        name="💕 亲密度系统",
        value="• `!我的亲密度` - 查看羁绊等级\n• @有余 说话 - 增加亲密值\n• 升级解锁特殊互动",
        inline=False
    )
    
    embed.add_field(
        name="🎮 娱乐功能",
        value="• `!抽卡` - 抽取稀有小狗卡片\n• `!点歌 [歌名]` - 点播音乐\n• `!签到` - 每日签到获取奖励\n• `!打工` - 每日打工模拟器",
        inline=False
    )
    
    embed.add_field(
        name="📋 基础命令",
        value="• `!帮助` 或 `!help` - 显示这个帮助\n• `!状态` 或 `!status` - 查看我的状态",
        inline=False
    )
    
    embed.add_field(
        name="🌤️ 天气运势",
        value="• `!天气` - 今日天气预报\n• `!运势` - 查看今日运势\n• 每日8:00自动播报",
        inline=False
    )
    
    embed.add_field(
        name="✨ 特殊触发",
        value="• 草 → 汪草！\n• ??? → 我也想知道！\n• 语音频道欢迎\n• 随机心情回复",
        inline=False
    )
    
    embed.set_footer(text="我是你的贴心小狗有余 🐕‍🦺 | 现在心情: " + get_mood_by_time()["mood"])
    
    await ctx.send(embed=embed)

@bot.command(name="状态", aliases=["status", "ping"])
async def status_command(ctx):
    """显示 bot 状态"""
    latency = round(bot.latency * 1000)
    
    embed = discord.Embed(
        title="🐶 小狗有余的状态",
        color=0x00FF00
    )
    
    embed.add_field(name="📡 延迟", value=f"{latency}ms", inline=True)
    embed.add_field(name="🌐 服务器数量", value=str(len(bot.guilds)), inline=True)
    embed.add_field(name="👥 用户数量", value=str(len(bot.users)), inline=True)
    
    embed.set_footer(text="汪汪！我很健康～")
    
    await ctx.send(embed=embed)

# 卡片系统数据
card_types = {
    "SSR": {"rarity": "SSR", "color": 0xFFD700, "rate": 0.03, "emoji": "✨"},
    "SR": {"rarity": "SR", "color": 0x9932CC, "rate": 0.12, "emoji": "🌟"},
    "R": {"rarity": "R", "color": 0x1E90FF, "rate": 0.25, "emoji": "⭐"},
    "N": {"rarity": "N", "color": 0x808080, "rate": 0.60, "emoji": "🔮"}
}

cards_database = {
    "SSR": ["传说小狗王", "黄金拉布拉多", "钻石贵宾犬", "神话哈士奇", "至尊柴犬"],
    "SR": ["精英边牧", "银色萨摩耶", "稀有柯基", "高贵金毛", "珍稀斗牛犬"],
    "R": ["可爱比熊", "活泼泰迪", "勇敢德牧", "温柔博美", "忠诚拉不拉多"],
    "N": ["普通小土狗", "街边小黄", "邻家小黑", "公园小白", "胡同小花"]
}

def get_mood_by_time():
    """根据时间获取小狗心情"""
    hour = datetime.now().hour
    
    if 6 <= hour < 12:  # 早上 6-12点
        return {
            "period": "早上",
            "mood": "精神饱满",
            "emoji": "🌅",
            "responses": [
                "汪汪！早上好！今天又是充满活力的一天呢！🐶☀️",
                "嗯嗯～早安！小狗有余已经准备好新的一天啦！🎾✨",
                "汪！主人早上好～今天想做什么呢？我陪你！🐕‍🦺💫"
            ]
        }
    elif 12 <= hour < 18:  # 下午 12-18点
        return {
            "period": "下午",
            "mood": "活跃玩耍",
            "emoji": "🌞",
            "responses": [
                "汪汪！下午好～想不想一起出去玩玩？🏃‍♂️🐶",
                "午安！现在正是玩耍的好时光呢～🎯✨",
                "汪！下午的阳光真好，我们去散步吧！☀️🐕"
            ]
        }
    elif 18 <= hour < 22:  # 晚上 18-22点
        return {
            "period": "傍晚",
            "mood": "温馨陪伴",
            "emoji": "🌅",
            "responses": [
                "汪～傍晚了呢，今天过得开心吗？🌇💕",
                "晚上好！一起看看夕阳吧～很美呢！🌄🐶",
                "汪汪～是不是该吃晚饭了？我也饿了！🍽️✨"
            ]
        }
    else:  # 夜晚 22-6点
        return {
            "period": "夜晚",
            "mood": "安静温柔",
            "emoji": "🌙",
            "responses": [
                "汪... 夜深了呢，要不要早点休息？我会守护你的梦境～🌙💤",
                "晚安～希望你今晚做个好梦！小狗会在梦里陪你的！✨🐶",
                "汪汪... 夜晚静静的，让我们一起享受这宁静的时光吧～🌌💫"
            ]
        }

# 亲密度系统函数
async def increase_affinity(user_id, channel):
    """增加用户亲密度"""
    user_id = str(user_id) if user_id else "unknown"
    if user_id not in affinity_data:
        affinity_data[user_id] = {"level": 0, "points": 0, "last_interaction": ""}
    
    # 每天最多增加 10 点亲密度
    today = datetime.now().strftime("%Y-%m-%d")
    if affinity_data[user_id]["last_interaction"] != today:
        affinity_data[user_id]["last_interaction"] = today
        affinity_data[user_id]["daily_gained"] = 0
    
    if affinity_data[user_id].get("daily_gained", 0) < 10:
        affinity_data[user_id]["points"] += 1
        affinity_data[user_id]["daily_gained"] = affinity_data[user_id].get("daily_gained", 0) + 1
        
        # 检查是否升级
        old_level = affinity_data[user_id]["level"]
        new_level = affinity_data[user_id]["points"] // 10  # 每10点升1级
        affinity_data[user_id]["level"] = new_level
        
        # 可爱的亲密度反应
        affection_responses = [
            "有余扑了上来，在你身上蹭蹭 🐶+1",
            "汪！有余开心地摇着尾巴 🐕‍🦺+1", 
            "有余舔了舔你的手 👅+1",
            "汪汪～有余觉得更喜欢你了 💕+1",
            "有余在你脚边转圈圈 🌀+1"
        ]
        
        await channel.send(random.choice(affection_responses))
        
        # 升级提示
        if new_level > old_level:
            level_names = ["陌生人", "认识", "朋友", "好友", "挚友", "家人", "灵魂伴侣"]
            level_name = level_names[min(new_level, len(level_names)-1)]
            await channel.send(f"🎉 恭喜！你和有余的关系升级了！\n**{level_name}** (等级 {new_level}) 🐶✨")

def get_work_event():
    """获取随机打工事件"""
    events = [
        {"text": "🧽 你今天帮忙舔了十个碗碟，收到了5块肉干奖励！", "reward": 5, "type": "success"},
        {"text": "🎾 你在公园捡了一整天的球，累坏了但很开心！", "reward": 3, "type": "tired"},
        {"text": "🐕‍🦺 你今天当了一天导盲犬，做了很有意义的工作！", "reward": 8, "type": "meaningful"},
        {"text": "💣 你误闯了垃圾场，被臭味熏得晕头转向！", "reward": 0, "type": "fail"},
        {"text": "🦴 你找到了一根超大的骨头，简直是狗生巅峰！", "reward": 10, "type": "jackpot"},
        {"text": "😴 你今天太懒了，整天都在睡觉！", "reward": 1, "type": "lazy"},
        {"text": "🚗 你帮邮递员追了一整天，虽然累但很有成就感！", "reward": 4, "type": "active"},
        {"text": "🍖 你在餐厅当了招待，客人都被你的可爱征服了！", "reward": 6, "type": "charming"},
        {"text": "🌧️ 下雨天你帮忙看门，虽然湿漉漉但很尽职！", "reward": 3, "type": "loyal"},
        {"text": "🎪 你在马戏团表演了精彩的杂技，观众们都鼓掌！", "reward": 7, "type": "performance"}
    ]
    return random.choice(events)

def get_weather_forecast():
    """获取天气预报（模拟数据）"""
    weathers = [
        {"weather": "晴天", "temp": "25°C", "emoji": "☀️", 
         "dog_advice": "今天阳光明媚，适合出去遛弯晒太阳！记得给我也晒晒肚皮～"},
        {"weather": "多云", "temp": "22°C", "emoji": "☁️", 
         "dog_advice": "多云天气很舒服呢！我们去公园玩飞盘怎么样？"},
        {"weather": "小雨", "temp": "18°C", "emoji": "🌧️", 
         "dog_advice": "下雨啦！在家陪我玩玩具吧，记得关好门窗哦～"},
        {"weather": "阴天", "temp": "20°C", "emoji": "🌫️", 
         "dog_advice": "阴天有点凉呢，出门记得加件衣服，我也要穿小马甲！"},
        {"weather": "大雨", "temp": "16°C", "emoji": "🌨️", 
         "dog_advice": "雨下得好大！今天就在家里陪我吧，外面太危险了汪！"},
        {"weather": "雪天", "temp": "2°C", "emoji": "❄️", 
         "dog_advice": "哇！下雪了！我想出去玩雪，但要穿厚厚的衣服哦！"},
        {"weather": "雾霾", "temp": "23°C", "emoji": "😷", 
         "dog_advice": "空气不好呢，今天少出门，在家做做运动就好～"}
    ]
    return random.choice(weathers)

def get_fortune():
    """获取今日运势"""
    fortunes = [
        {"luck": "超级幸运", "emoji": "🌟", "color": 0xFFD700,
         "message": "今天是你的幸运日！什么事情都会很顺利的，汪汪！"},
        {"luck": "很幸运", "emoji": "✨", "color": 0x9370DB,
         "message": "今天运气不错哦！适合尝试新事物，我陪你一起！"},
        {"luck": "还不错", "emoji": "🍀", "color": 0x32CD32,
         "message": "今天是平稳的一天，做什么都要认真哦～"},
        {"luck": "一般般", "emoji": "🌤️", "color": 0xFFB6C1,
         "message": "今天要小心一点呢，不过有我陪着你不用怕！"},
        {"luck": "要小心", "emoji": "⚠️", "color": 0xFF6347,
         "message": "今天可能会有小挫折，但是别担心，明天会更好的汪！"}
    ]
    return random.choice(fortunes)

# OpenAI 对话命令
@bot.command(name="对话", aliases=["chat", "ai"])
async def chat_command(ctx, *, message: str = None):
    """与 AI 对话"""
    if not message:
        await ctx.send("汪？你想和我聊什么呢？请在命令后面加上你想说的话～ 🐶\n例如：`!对话 今天天气怎么样？`")
        return
    
    try:
        # 创建 OpenAI 客户端
        client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        # 构建对话
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "你是一只可爱的小狗叫'有余'，性格活泼可爱，说话要带有狗狗的特色，经常用'汪'来表达，用中文回答，保持友善和有趣。回答要简洁但有个性。"},
                {"role": "user", "content": message}
            ],
            max_tokens=200,
            temperature=0.8
        )
        
        ai_response = response.choices[0].message.content
        
        embed = discord.Embed(
            title="🐶 小狗有余的回答",
            description=ai_response,
            color=0xFFB6C1
        )
        embed.set_footer(text=f"回答给 {ctx.author.display_name}")
        
        await ctx.send(embed=embed)
        
    except Exception as e:
        logger.error(f"OpenAI API error: {e}")
        await ctx.send("汪汪... 我现在有点累，脑子转不动了！稍后再试试吧～ 😅🐶")

# 抽卡命令
@bot.command(name="抽卡", aliases=["gacha", "draw"])
async def gacha_command(ctx):
    """抽卡系统"""
    user_id = str(ctx.author.id) if ctx.author else "unknown"
    
    # 初始化用户数据
    if user_id not in card_collection:
        card_collection[user_id] = {"cards": [], "draws": 0}
    
    # 随机抽取卡片
    rand = random.random()
    rarity = None
    
    if rand <= card_types["SSR"]["rate"]:
        rarity = "SSR"
    elif rand <= card_types["SSR"]["rate"] + card_types["SR"]["rate"]:
        rarity = "SR"
    elif rand <= card_types["SSR"]["rate"] + card_types["SR"]["rate"] + card_types["R"]["rate"]:
        rarity = "R"
    else:
        rarity = "N"
    
    # 随机选择卡片
    card_name = random.choice(cards_database[rarity])
    card_info = card_types[rarity]
    
    # 记录抽卡
    card_collection[user_id]["cards"].append({"name": card_name, "rarity": rarity})
    card_collection[user_id]["draws"] += 1
    
    # 创建结果embed
    embed = discord.Embed(
        title=f"{card_info['emoji']} 抽卡结果！",
        description=f"**{card_name}**\n稀有度：{rarity}",
        color=card_info["color"]
    )
    embed.add_field(name="总抽卡次数", value=card_collection[user_id]["draws"], inline=True)
    embed.add_field(name="收藏卡片数", value=len(card_collection[user_id]["cards"]), inline=True)
    embed.set_footer(text=f"{ctx.author.display_name} 的抽卡 🐶")
    
    congratulations = {
        "SSR": "汪汪汪！！！恭喜获得超稀有卡片！！！✨🎉",
        "SR": "汪汪！好厉害，稀有卡片！🌟💫",
        "R": "汪！不错的卡片呢～⭐🐶",
        "N": "汪～虽然是普通卡片，但每张都有自己的可爱之处！🔮💕"
    }
    
    await ctx.send(congratulations[rarity])
    await ctx.send(embed=embed)

# 点歌命令
@bot.command(name="点歌", aliases=["music", "song"])
async def music_command(ctx, *, song_name: str = None):
    """点歌功能"""
    if not song_name:
        await ctx.send("汪？你想听什么歌呢？请告诉我歌名～ 🎵\n例如：`!点歌 小狗圆舞曲`")
        return
    
    # 模拟音乐搜索结果
    music_responses = [
        f"汪汪！正在为你播放《{song_name}》～ 🎵🐶",
        f"好的！《{song_name}》现在开始播放！一起摇摆吧～ 🎶✨",
        f"汪！找到了《{song_name}》！这首歌我也很喜欢呢～ 🎼💕",
        f"《{song_name}》已加入播放列表！让我们一起享受音乐吧～ 🎵🎉"
    ]
    
    embed = discord.Embed(
        title="🎵 小狗点歌台",
        description=f"正在播放：**{song_name}**",
        color=0xFF69B4
    )
    embed.add_field(name="🎧 状态", value="正在播放", inline=True)
    embed.add_field(name="🕒 时长", value="3:30", inline=True)
    embed.add_field(name="👤 点歌人", value=ctx.author.display_name, inline=True)
    embed.set_footer(text="汪汪～和小狗一起听歌吧！🐶🎶")
    
    await ctx.send(random.choice(music_responses))
    await ctx.send(embed=embed)

# 签到命令
@bot.command(name="签到", aliases=["checkin", "daily"])
async def checkin_command(ctx):
    """每日签到系统"""
    user_id = str(ctx.author.id) if ctx.author else "unknown"
    today = datetime.now().strftime("%Y-%m-%d")
    
    # 初始化用户签到数据
    if user_id not in checkin_data:
        checkin_data[user_id] = {"last_checkin": "", "streak": 0, "total_days": 0}
    
    user_checkin = checkin_data[user_id]
    
    # 检查是否已经签到
    if user_checkin["last_checkin"] == today:
        await ctx.send("汪汪～你今天已经签到过了！明天再来吧～ 🐶💕")
        return
    
    # 检查连续签到
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    if user_checkin["last_checkin"] == yesterday:
        user_checkin["streak"] += 1
    else:
        user_checkin["streak"] = 1
    
    user_checkin["last_checkin"] = today
    user_checkin["total_days"] += 1
    
    # 随机奖励
    rewards = ["狗粮", "小骨头", "网球", "飞盘", "小玩具", "美味零食"]
    reward = random.choice(rewards)
    bonus_coins = random.randint(10, 50) + (user_checkin["streak"] * 5)
    
    embed = discord.Embed(
        title="🐶 每日签到成功！",
        description=f"汪汪！欢迎回来～今天也要开心哦！",
        color=0x32CD32
    )
    embed.add_field(name="🎁 今日奖励", value=f"{reward} + {bonus_coins}金币", inline=True)
    embed.add_field(name="🔥 连续签到", value=f"{user_checkin['streak']}天", inline=True)
    embed.add_field(name="📅 累计签到", value=f"{user_checkin['total_days']}天", inline=True)
    
    # 连续签到奖励
    if user_checkin["streak"] >= 7:
        embed.add_field(name="🌟 连续奖励", value="一周连续签到！额外奖励！", inline=False)
    
    embed.set_footer(text="明天记得继续签到哦～🐕‍🦺")
    
    await ctx.send(embed=embed)

# 心情命令
@bot.command(name="心情", aliases=["mood", "时间"])
async def mood_command(ctx):
    """查看小狗当前心情"""
    mood_info = get_mood_by_time()
    
    embed = discord.Embed(
        title=f"{mood_info['emoji']} 小狗有余的{mood_info['period']}心情",
        description=f"**当前心情**: {mood_info['mood']}",
        color=0xFFB6C1
    )
    
    response = random.choice(mood_info["responses"])
    embed.add_field(name="💬 有余想说", value=response, inline=False)
    
    current_time = datetime.now().strftime("%H:%M")
    embed.set_footer(text=f"现在时间：{current_time} | 小狗时间表🐶")
    
    await ctx.send(embed=embed)

# 亲密度查询命令
@bot.command(name="我的亲密度", aliases=["affinity", "bond", "亲密度"])
async def affinity_command(ctx):
    """查看与有余的亲密度等级"""
    user_id = str(ctx.author.id) if ctx.author else "unknown"
    
    if user_id not in affinity_data:
        affinity_data[user_id] = {"level": 0, "points": 0, "last_interaction": ""}
    
    user_affinity = affinity_data[user_id]
    level = user_affinity["level"]
    points = user_affinity["points"]
    next_level_points = (level + 1) * 10
    progress = points % 10
    
    level_names = ["陌生人", "认识", "朋友", "好友", "挚友", "家人", "灵魂伴侣"]
    level_name = level_names[min(level, len(level_names)-1)]
    
    # 不同等级的描述
    level_descriptions = {
        0: "我们还不太熟悉呢～多和我聊聊天吧！",
        1: "我开始记住你了！你是个不错的人类～",
        2: "我们是朋友了！我很喜欢你呢！🐕",
        3: "你是我的好朋友！我超级信任你！💕",
        4: "我们是挚友！你在我心中很重要！✨",
        5: "你就像我的家人一样！我好爱你！💖",
        6: "我们是灵魂伴侣！永远在一起！💫"
    }
    
    description = level_descriptions.get(level, "你和我的关系已经超越了一切！🌟")
    
    embed = discord.Embed(
        title="🐶 有余的羁绊等级",
        description=f"你和小狗有余的关系：**{level_name}**",
        color=0xFF69B4
    )
    
    embed.add_field(name="💕 亲密度等级", value=f"Level {level}", inline=True)
    embed.add_field(name="⭐ 亲密值", value=f"{points} 点", inline=True)
    embed.add_field(name="📈 下级进度", value=f"{progress}/10", inline=True)
    embed.add_field(name="💬 有余的话", value=description, inline=False)
    
    # 进度条
    progress_bar = "█" * progress + "░" * (10 - progress)
    embed.add_field(name="📊 升级进度", value=f"`{progress_bar}`", inline=False)
    
    embed.set_footer(text="每天@有余最多可获得10点亲密值哦～")
    
    await ctx.send(embed=embed)

# 打工模拟器命令
@bot.command(name="打工", aliases=["work", "job"])
async def work_command(ctx):
    """每日打工模拟器"""
    user_id = str(ctx.author.id) if ctx.author else "unknown"
    today = datetime.now().strftime("%Y-%m-%d")
    
    # 初始化用户打工数据
    if user_id not in work_simulation:
        work_simulation[user_id] = {"last_work": "", "total_earnings": 0, "work_count": 0}
    
    user_work = work_simulation[user_id]
    
    # 检查是否已经打工
    if user_work["last_work"] == today:
        await ctx.send("汪汪～你今天已经打过工了！明天再来吧～ 🐶💼\n记住：狗狗也需要休息的！😴")
        return
    
    # 获取随机打工事件
    event = get_work_event()
    
    # 更新数据
    user_work["last_work"] = today
    user_work["total_earnings"] += event["reward"]
    user_work["work_count"] += 1
    
    # 创建结果embed
    color_map = {
        "success": 0x32CD32,
        "tired": 0xFFD700, 
        "meaningful": 0x9370DB,
        "fail": 0xFF6347,
        "jackpot": 0xFFD700,
        "lazy": 0x808080,
        "active": 0x1E90FF,
        "charming": 0xFF69B4,
        "loyal": 0x4169E1,
        "performance": 0xFF4500
    }
    
    embed = discord.Embed(
        title="🐶 今日打工报告",
        description=event["text"],
        color=color_map.get(event["type"], 0x4169E1)
    )
    
    embed.add_field(name="💰 今日收入", value=f"{event['reward']} 块肉干", inline=True)
    embed.add_field(name="📊 累计收入", value=f"{user_work['total_earnings']} 块肉干", inline=True)
    embed.add_field(name="📅 工作天数", value=f"{user_work['work_count']} 天", inline=True)
    
    # 特殊事件的额外反应
    if event["type"] == "jackpot":
        embed.add_field(name="🎉 特殊奖励", value="超级幸运日！", inline=False)
    elif event["type"] == "fail":
        embed.add_field(name="😅 安慰", value="没关系，明天会更好的！", inline=False)
    
    embed.set_footer(text="明天继续努力工作吧！🐕‍🦺")
    
    await ctx.send(embed=embed)

# 测试亲密度命令（用于调试）
@bot.command(name="测试亲密度", aliases=["test_affinity", "测试"])
async def test_affinity_command(ctx):
    """测试亲密度功能"""
    await ctx.send("正在测试亲密度系统...")
    await increase_affinity(ctx.author.id, ctx.channel)
    await ctx.send("测试完成！请查看 `!我的亲密度`")

# 语音频道事件监听
@bot.event
async def on_voice_state_update(member, before, after):
    """监听语音频道变化"""
    try:
        # 用户加入语音频道
        if before.channel is None and after.channel is not None:
            # 找到合适的文本频道发送欢迎消息
            text_channel = None
            for channel in member.guild.text_channels:
                if channel.permissions_for(member.guild.me).send_messages:
                    text_channel = channel
                    break
            
            if text_channel:
                welcome_messages = [
                    f"🐾 {member.display_name} 来了！全员欢迎我家狗狗上线！汪汪～",
                    f"汪！{member.display_name} 进入语音啦！大家快来玩耍～ 🎤✨",
                    f"嗯嗯！{member.display_name} 上线咯！有余也想和大家一起聊天！🐶💕",
                    f"哇！{member.display_name} 出现了！快来吸狗！🐕‍🦺💫"
                ]
                await text_channel.send(random.choice(welcome_messages))
                
    except Exception as e:
        logger.error(f"Voice state update error: {e}")

# 天气播报命令
@bot.command(name="天气", aliases=["weather", "天气预报"])
async def weather_command(ctx):
    """查看今日天气"""
    weather = get_weather_forecast()
    
    embed = discord.Embed(
        title=f"{weather['emoji']} 今日天气预报",
        description=f"**{weather['weather']}** | {weather['temp']}",
        color=0x87CEEB
    )
    
    embed.add_field(
        name="🐶 有余的建议", 
        value=weather['dog_advice'], 
        inline=False
    )
    
    current_time = datetime.now().strftime("%H:%M")
    embed.set_footer(text=f"播报时间：{current_time} | 小狗天气台🐕‍🦺")
    
    await ctx.send(embed=embed)

# 运势命令
@bot.command(name="运势", aliases=["fortune", "luck"])
async def fortune_command(ctx):
    """查看今日运势"""
    fortune = get_fortune()
    
    embed = discord.Embed(
        title=f"{fortune['emoji']} 今日运势",
        description=f"**{fortune['luck']}**",
        color=fortune['color']
    )
    
    embed.add_field(
        name="🔮 运势解读", 
        value=fortune['message'], 
        inline=False
    )
    
    # 根据运势给出不同的狗狗表情
    if fortune['luck'] == "超级幸运":
        embed.set_thumbnail(url="https://i.imgur.com/placeholder_happy_dog.png")
    elif fortune['luck'] == "要小心":
        embed.set_thumbnail(url="https://i.imgur.com/placeholder_worried_dog.png")
    
    embed.set_footer(text="运势仅供参考，开心最重要汪！🐶")
    
    await ctx.send(embed=embed)

# 定时天气播报任务
@tasks.loop(time=datetime.strptime("08:00", "%H:%M").time())
async def daily_weather_broadcast():
    """每日早晨8点自动播报天气"""
    try:
        weather = get_weather_forecast()
        
        # 早晨问候语
        morning_greetings = [
            "汪汪！早上好～今天的天气预报来啦！",
            "早安！小狗气象台为您播报今日天气～",
            "嗯嗯～新的一天开始了！让我告诉你今天的天气吧！",
            "汪！起床啦起床啦！天气预报时间到～"
        ]
        
        embed = discord.Embed(
            title="🌅 早安天气播报",
            description=f"**{weather['weather']}** | {weather['temp']} {weather['emoji']}",
            color=0xFFD700
        )
        
        embed.add_field(
            name="☀️ 今日建议", 
            value=weather['dog_advice'], 
            inline=False
        )
        
        embed.add_field(
            name="💕 早安问候", 
            value=random.choice(morning_greetings), 
            inline=False
        )
        
        embed.set_footer(text="每日8:00自动播报 | 小狗天气台🐕‍🦺")
        
        # 发送到所有服务器的第一个可用频道
        for guild in bot.guilds:
            for channel in guild.text_channels:
                if channel.permissions_for(guild.me).send_messages:
                    await channel.send(embed=embed)
                    break  # 每个服务器只发送一次
                    
        logger.info("Daily weather broadcast sent successfully")
        
    except Exception as e:
        logger.error(f"Daily weather broadcast error: {e}")

@daily_weather_broadcast.before_loop
async def before_daily_weather():
    """等待bot准备好再开始定时任务"""
    await bot.wait_until_ready()

# 连接处理
async def main():
    """主函数"""
    # 从环境变量获取 token
    token = os.getenv("DISCORD_TOKEN") or os.getenv("DISCORD_BOT_TOKEN")
    
    if not token:
        logger.error("❌ Discord bot token not found in environment variables!")
        logger.error("Please set DISCORD_TOKEN or DISCORD_BOT_TOKEN in your environment/secrets")
        return
    
    try:
        logger.info("🚀 Starting Discord bot...")
        await bot.start(token)
    except discord.LoginFailure:
        logger.error("❌ Invalid Discord token! Please check your token.")
    except discord.HTTPException as e:
        logger.error(f"❌ HTTP error occurred: {e}")
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}", exc_info=True)
    finally:
        if not bot.is_closed():
            await bot.close()

# 优雅关闭处理
async def shutdown():
    """优雅关闭 bot"""
    logger.info("🛑 Shutting down bot...")
    if not bot.is_closed():
        await bot.close()

if __name__ == "__main__":
    try:
        # 运行 bot
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Received keyboard interrupt, shutting down...")
        asyncio.run(shutdown())
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}", exc_info=True)
