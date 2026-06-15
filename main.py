import discord
from discord import app_commands
import random
import time
import asyncio

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)

OWNER_ID = 416512447386615808

data = {}
cooldowns = {}
streak = {}

# ---------------- USER ----------------
def get_user(uid):
    if uid not in data:
        data[uid] = {"coins": 0, "last_game": "Yok"}
    return data[uid]

# ---------------- EMBED (DÜZELTİLDİ) ----------------
def base_embed(title: str):
    return discord.Embed(title=title, color=0xffd700)

# ---------------- READY ----------------
@client.event
async def on_ready():
    await tree.sync()
    print("Bot hazır!")

# ---------------- MAAŞ ----------------
@tree.command(name="maaş", description="Maaş al")
async def maas(interaction: discord.Interaction):
    user = get_user(interaction.user.id)
    uid = interaction.user.id
    now = time.time()

    if uid in cooldowns and now - cooldowns[uid] < 86400:
        remaining = int(86400 - (now - cooldowns[uid]))
        await interaction.response.send_message(
            f"⏳ {remaining//3600}h {(remaining%3600)//60}m kaldı"
        )
        return

    streak[uid] = streak.get(uid, 0) + 1
    reward = 30000 + (streak[uid] - 1) * 2000

    user["coins"] += reward
    user["last_game"] = "Maaş"
    cooldowns[uid] = now

    embed = base_embed("💼 MAAŞ")
    embed.description = f"💼 Maaş aldın!\n📈 Streak: {streak[uid]}\n💰 +{reward}"
    await interaction.response.send_message(embed=embed)

# ---------------- SLOT ----------------
@tree.command(name="slot", description="Slot oyunu")
async def slot(interaction: discord.Interaction, bet: str):
    user = get_user(interaction.user.id)

    if not bet.isdigit():
        await interaction.response.send_message("❌ Sadece sayı gir")
        return

    bet = int(bet)

    if bet <= 0:
        await interaction.response.send_message("❌ Geçersiz bahis")
        return

    if user["coins"] < bet:
        await interaction.response.send_message("❌ Yetersiz bakiye")
        return

    icons = ["🍒", "🍋", "🍇", "💎", "7️⃣"]

    embed = base_embed("SLOT")
    embed.description = "Dönüyor..."

    await interaction.response.send_message(embed=embed)
    msg = await interaction.original_response()

    for _ in range(3):
        a, b, c = random.choices(icons, k=3)
        embed.description = f"| {a} | {b} | {c} |"
        await msg.edit(embed=embed)
        await asyncio.sleep(0.5)

    win = random.random() < 0.5

    if win:
        reward = bet * 2
        user["coins"] += reward
        embed.color = 0x00ff00
        embed.description = f"| {a} | {b} | {c} |\n🔥 KAZANDIN!\n💰 +{reward}"
    else:
        user["coins"] -= bet
        embed.color = 0xff0000
        embed.description = f"| {a} | {b} | {c} |\n😢 KAYBETTİN\n💸 -{bet}"

    await msg.edit(embed=embed)

# ---------------- BLACKJACK ----------------
@tree.command(name="blackjack", description="Blackjack")
async def blackjack(interaction: discord.Interaction, bet: str):
    user = get_user(interaction.user.id)

    if not bet.isdigit():
        await interaction.response.send_message("❌ Sadece sayı gir")
        return

    bet = int(bet)

    if bet <= 0:
        await interaction.response.send_message("❌ Geçersiz bahis")
        return

    if user["coins"] < bet:
        await interaction.response.send_message("❌ Yetersiz bakiye")
        return

    player = random.randint(15, 23)
    dealer = random.randint(15, 23)

    def fix(x):
        return "Bust" if x > 21 else str(x)

    if player > 21:
        reward = 0
        msg = "😵 Kaybettin"
        user["coins"] -= bet
    elif dealer > 21 or player > dealer:
        reward = bet * 2
        msg = "🎉 Kazandın 2X!"
        user["coins"] += reward
    else:
        reward = 0
        msg = "😢 Kaybettin"
        user["coins"] -= bet

    embed = base_embed("🃏 BLACKJACK")
    embed.description = f"🃏 Sen: {fix(player)} | Dealer: {fix(dealer)}\n{msg}\n💰 {reward}"
    await interaction.response.send_message(embed=embed)

# ---------------- TRANSFER ----------------
@tree.command(name="transfer", description="Coin gönder")
async def transfer(interaction: discord.Interaction, user: discord.Member, amount: str):

    sender = get_user(interaction.user.id)
    receiver = get_user(user.id)

    if not amount.isdigit():
        await interaction.response.send_message("❌ Sadece sayı gir")
        return

    amount = int(amount)

    if amount <= 0:
        await interaction.response.send_message("❌ Geçersiz miktar")
        return

    if sender["coins"] < amount:
        await interaction.response.send_message("❌ Yetersiz bakiye")
        return

    sender["coins"] -= amount
    receiver["coins"] += amount

    embed = base_embed("💸 TRANSFER")
    embed.description = f"💸 {interaction.user.mention} → {user.mention}\n+{amount}"
    await interaction.response.send_message(embed=embed)

# ---------------- PROFİL ----------------
@tree.command(name="gelir", description="Profil")
async def gelir(interaction: discord.Interaction):
    user = get_user(interaction.user.id)

    embed = base_embed("👤 PROFİL")
    embed.description = (
        f"👤 {interaction.user.name}\n"
        f"💰 {user['coins']}\n"
        f"🎮 {user['last_game']}"
    )

    await interaction.response.send_message(embed=embed)

# ---------------- YARDIM ----------------
@tree.command(name="yardım", description="Komutlar")
async def yardim(interaction: discord.Interaction):
    await interaction.response.send_message(
        "/maaş /slot /blackjack /transfer /gelir /sil /aşk /avatar /ban /sustur /rol-ver"
    )

# ---------------- ADDMONEY ----------------
@tree.command(name="addmoney", description="Admin para")
async def addmoney(interaction: discord.Interaction, user: discord.Member, amount: str):

    if interaction.user.id != OWNER_ID:
        await interaction.response.send_message("❌ Yetkin yok", ephemeral=True)
        return

    if not amount.isdigit():
        await interaction.response.send_message("❌ Sadece sayı gir")
        return

    amount = int(amount)

    u = get_user(user.id)
    u["coins"] += amount

    await interaction.response.send_message(f"💰 +{amount}")

# ---------------- SİL ----------------
@tree.command(name="sil", description="Mesaj sil")
async def sil(interaction: discord.Interaction, adet: int):

    if not interaction.user.guild_permissions.manage_messages:
        await interaction.response.send_message("❌ Yetkin yok", ephemeral=True)
        return

    if adet <= 0 or adet > 100:
        await interaction.response.send_message("❌ 1-100 arası gir")
        return

    await interaction.response.defer(ephemeral=True)
    deleted = await interaction.channel.purge(limit=adet)
    await interaction.followup.send(f"🧹 {len(deleted)} mesaj silindi")

# ---------------- ❤️ AŞK ÖLÇER ----------------
@tree.command(name="aşk", description="Aşk ölçer")
async def ask(interaction: discord.Interaction, user1: discord.Member, user2: discord.Member):
    percent = random.randint(0, 100)

    embed = base_embed("💘 AŞK ÖLÇER")
    embed.description = (
        f"❤️ {user1.mention} + {user2.mention}\n"
        f"💘 Aşk: %{percent}"
    )

    await interaction.response.send_message(embed=embed)

# ---------------- 🖼️ AVATAR ----------------
@tree.command(name="avatar", description="Avatar göster")
async def avatar(interaction: discord.Interaction, user: discord.Member = None):
    user = user or interaction.user
    embed = base_embed("🖼️ AVATAR")
    embed.set_image(url=user.avatar.url)
    await interaction.response.send_message(embed=embed)

# ---------------- 🔨 BAN ----------------
@tree.command(name="ban", description="Ban at")
async def ban(interaction: discord.Interaction, user: discord.Member, reason: str = "Sebep yok"):

    if not interaction.user.guild_permissions.ban_members:
        await interaction.response.send_message("❌ Yetkin yok", ephemeral=True)
        return

    await user.ban(reason=reason)

    embed = base_embed("🔨 BAN")
    embed.description = f"🔨 {user} banlandı\n📌 {reason}"
    await interaction.response.send_message(embed=embed)

# ---------------- 🔇 SUSTUR ----------------
@tree.command(name="sustur", description="Mute at")
async def sustur(interaction: discord.Interaction, user: discord.Member, dakika: int):

    if not interaction.user.guild_permissions.moderate_members:
        await interaction.response.send_message("❌ Yetkin yok", ephemeral=True)
        return

    duration = discord.utils.utcnow() + discord.timedelta(minutes=dakika)
    await user.timeout(duration)

    await interaction.response.send_message(f"🔇 {user} {dakika} dakika susturuldu")

# ---------------- 🎭 ROL VER ----------------
@tree.command(name="rol-ver", description="Rol ver")
async def rol_ver(interaction: discord.Interaction, user: discord.Member, role: discord.Role):

    if not interaction.user.guild_permissions.manage_roles:
        await interaction.response.send_message("❌ Yetkin yok", ephemeral=True)
        return

    await user.add_roles(role)

    await interaction.response.send_message(f"🎭 {user} → {role} verildi")

import os
client.run(os.getenv("TOKEN"))