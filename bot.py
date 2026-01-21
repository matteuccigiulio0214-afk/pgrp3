import discord
from discord import app_commands
from discord.ext import commands
import requests
import json
import os

TOKEN = os.getenv ("DISCORD_TOKEN")

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

config = {
    "segnalazioni": None,
    "revoca": None,
    "assistenza_vc": None,
    "assistenza_msg": None
}

def roblox_avatar(user_id):
    url = f"https://thumbnails.roblox.com/v1/users/avatar-headshot?userIds={user_id}&size=420x420&format=Png"
    r = requests.get(url).json()
    return r["data"][0]["imageUrl"]

# -------- BOT READY --------
@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Online come {bot.user}")

# -------- SETUP --------
@bot.tree.command(name="setup")
@app_commands.describe(
    segnalazioni="Canale segnalazioni",
    revoca="Canale revoca ban",
    assistenza_vc="Canale vocale assistenza",
    assistenza_msg="Canale messaggi assistenza"
)
async def setup(interaction: discord.Interaction,
    segnalazioni: discord.TextChannel,
    revoca: discord.TextChannel,
    assistenza_vc: discord.VoiceChannel,
    assistenza_msg: discord.TextChannel):

    config["segnalazioni"] = segnalazioni.id
    config["revoca"] = revoca.id
    config["assistenza_vc"] = assistenza_vc.id
    config["assistenza_msg"] = assistenza_msg.id

    await interaction.response.send_message("✅ Setup completato", ephemeral=True)

    if not interaction.guild.voice_client:
        await assistenza_vc.connect()

# -------- PULSANTE REVOCA --------
class RevocaView(discord.ui.View):
    def __init__(self, revoca_id):
        super().__init__(timeout=None)
        self.revoca_id = revoca_id

    @discord.ui.button(label="⛔ Revoca BAN", style=discord.ButtonStyle.danger)
    async def revoca(self, interaction: discord.Interaction, button: discord.ui.Button):
        canale = interaction.guild.get_channel(self.revoca_id)
        await interaction.response.send_message(
            f"👉 Vai qui per la revoca: {canale.mention}",
            ephemeral=True
        )

# -------- COMANDO BASE --------
async def registra(interaction, tipo, nome, roblox_id, motivo, giorni):
    avatar = roblox_avatar(roblox_id)

    embed = discord.Embed(
        title=f"⚠️ {tipo}",
        color=discord.Color.red()
    )
    embed.set_thumbnail(url=avatar)
    embed.add_field(name="👤 Utente", value=nome, inline=False)
    embed.add_field(name="🆔 ID Roblox", value=roblox_id, inline=False)
    embed.add_field(name="📄 Motivazione", value=motivo, inline=False)

    if tipo == "BAN":
        durata = "Permanente" if giorni == 0 else f"{giorni} giorni"
        embed.add_field(name="⏳ Durata", value=durata, inline=False)

    embed.add_field(name="🛡️ Staffer", value=interaction.user.mention)

    canale = interaction.guild.get_channel(config["segnalazioni"])
    await canale.send(
        embed=embed,
        view=RevocaView(config["revoca"])
    )

    await interaction.response.send_message("✅ Segnalazione registrata", ephemeral=True)

# -------- COMANDI --------
@bot.tree.command(name="registra-ban")
async def registra_ban(interaction: discord.Interaction, nome: str, roblox_id: int, motivo: str, giorni: int):
    await registra(interaction, "BAN", nome, roblox_id, motivo, giorni)

@bot.tree.command(name="registra-warn")
async def registra_warn(interaction: discord.Interaction, nome: str, roblox_id: int, motivo: str):
    await registra(interaction, "WARN", nome, roblox_id, motivo, 0)

@bot.tree.command(name="registra-kick")
async def registra_kick(interaction: discord.Interaction, nome: str, roblox_id: int, motivo: str):
    await registra(interaction, "KICK", nome, roblox_id, motivo, 0)

# -------- ASSISTENZA VOCALE --------
@bot.event
async def on_voice_state_update(member, before, after):
    if after.channel and after.channel.id == config["assistenza_vc"]:
        vc = member.guild.voice_client
        if vc:
           await canale.send(
    "🔊 Benvenuto/a nell'assistenza di **Perugia RP V.2**, "
    "a breve uno staffer sarà da lei"
)

        canale = member.guild.get_channel(config["assistenza_msg"])
        await canale.send(f"🔔 {member.mention} è entrato in assistenza")

bot.run(TOKEN)
