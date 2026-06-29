import discord
from discord.ui import Button, View
from discord.ext import commands
import random
import os

# ดึงค่า TOKEN จาก Environment Variable เพื่อความปลอดภัย
TOKEN = os.environ.get('DISCORD_BOT_TOKEN')

# ใส่ ID เซิร์ฟเวอร์ที่นี่
GUILD_ID = 1512837517890682930 
# ใส่ ID ยศที่ต้องการให้ตอนยืนยันตัวตน
VERIFICATION_ROLE_ID = 1512850411554345030
# ใส่ ID ช่องสำหรับแจ้งเตือนแอดมินเมื่อมีคำปรึกษา CQB ใหม่
ADMIN_CHANNEL_ID = 1520774786697920552

# ตั้งค่ายศที่ต้องการให้เลือกเองได้ { "ชื่อที่แสดงบนปุ่ม": ID_ยศ }
SELF_ROLES = {
    "🏯ชมรมroblox": 1515205720445026404, 
    "6️⃣ชมรมดินน้ำมัน": 1520756015317123142,
}

intents = discord.Intents.default()
intents.members = True  
intents.message_content = True 

bot = commands.Bot(command_prefix='!', intents=intents)

nickname_suggestions = [
    "สมาชิกบ้านโด้",
    "สมาชิกบ้านโก๊ะ",
    "สมาชิกบ้านหยก"
]

# --- ระบบยืนยันตัวตน ---

class VerifyView(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="ยืนยันตัวตน", style=discord.ButtonStyle.primary, custom_id="verify_button")
    async def verify_button_callback(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(NicknameModal())

class NicknameModal(discord.ui.Modal, title="กรอกชื่อเล่นของคุณ"):
    nickname_input = discord.ui.TextInput(
        label="ชื่อเล่น",
        placeholder="กรุณากรอกชื่อเล่นของคุณ",
        max_length=20,
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        user_nickname = self.nickname_input.value
        confirm_view = ConfirmView(user_nickname)
        await interaction.response.send_message(f"คุณต้องการใช้ชื่อเล่นว่า `{user_nickname}` ใช่หรือไม่?", view=confirm_view, ephemeral=True)

class ConfirmView(View):
    def __init__(self, nickname):
        super().__init__(timeout=None)
        self.nickname = nickname

    @discord.ui.button(label="ตกลง", style=discord.ButtonStyle.success, custom_id="confirm_button")
    async def confirm_button_callback(self, interaction: discord.Interaction, button: Button):
        member = interaction.user
        guild = interaction.guild

        role = guild.get_role(VERIFICATION_ROLE_ID)
        if role:
            try:
                await member.add_roles(role)
            except discord.Forbidden:
                await interaction.response.edit_message(content="บอทไม่มีสิทธิ์ให้ยศ กรุณาตรวจสอบสิทธิ์ของบอท", view=None)
                return
        else:
            await interaction.response.edit_message(content="ไม่พบยศที่กำหนดสำหรับการยืนยันตัวตน", view=None)
            return

        random_nickname = random.choice(nickname_suggestions)
        new_nickname = f"{random_nickname} | {self.nickname}"
        try:
            await member.edit(nick=new_nickname)
            await interaction.response.edit_message(content=f"ยืนยันตัวตนเรียบร้อย! คุณได้เข้าบ้าน `{random_nickname}` และชื่อถูกเปลี่ยนเป็น `{new_nickname}`", view=None)
        except discord.Forbidden:
            await interaction.response.edit_message(content="บอทไม่มีสิทธิ์เปลี่ยนชื่อของคุณ (อาจเพราะยศคุณสูงกว่าบอท)", view=None)

    @discord.ui.button(label="ยกเลิก", style=discord.ButtonStyle.danger, custom_id="cancel_button")
    async def cancel_button_callback(self, interaction: discord.Interaction, button: Button):
        await interaction.response.edit_message(content="การยืนยันตัวตนถูกยกเลิก", view=None)

# --- ระบบเลือกยศเอง ---

class SelfRoleButton(discord.ui.Button):
    def __init__(self, role_name: str, role_id: int):
        super().__init__(label=role_name, style=discord.ButtonStyle.secondary, custom_id=f"self_role_{role_id}")
        self.role_id = role_id

    async def callback(self, interaction: discord.Interaction):
        guild = interaction.guild
        member = interaction.user
        role = guild.get_role(self.role_id)

        if role:
            try:
                if role in member.roles:
                    await member.remove_roles(role)
                    await interaction.response.send_message(f"ลบยศ `{role.name}` ออกแล้ว", ephemeral=True)
                else:
                    await member.add_roles(role)
                    await interaction.response.send_message(f"รับยศ `{role.name}` สำเร็จ", ephemeral=True)
            except discord.Forbidden:
                await interaction.response.send_message("บอทไม่มีสิทธิ์จัดการยศนี้", ephemeral=True)
        else:
            await interaction.response.send_message("ไม่พบยศที่กำหนด", ephemeral=True)

class SelfRoleView(View):
    def __init__(self):
        super().__init__(timeout=None)
        for role_name, role_id in SELF_ROLES.items():
            self.add_item(SelfRoleButton(role_name, role_id))

# --- ระบบปรึกษา CQB ---

class CQBConsultView(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="ปรึกษาด้าน CQB", style=discord.ButtonStyle.blurple, custom_id="cqb_consult_button")
    async def cqb_consult_button_callback(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(CQBConsultModal(original_channel_id=interaction.channel_id))

class CQBConsultModal(discord.ui.Modal, title="ปรึกษาด้าน CQB"):
    def __init__(self, original_channel_id: int):
        super().__init__()
        self.original_channel_id = original_channel_id

    consult_topic = discord.ui.TextInput(
        label="หัวข้อที่ต้องการปรึกษา",
        placeholder="เช่น กลยุทธ์การบุก, การเคลียร์ห้อง, การใช้อุปกรณ์",
        max_length=200,
        required=True
    )
    consult_details = discord.ui.TextInput(
        label="รายละเอียดเพิ่มเติม (ถ้ามี)",
        placeholder="อธิบายสถานการณ์หรือคำถามของคุณให้ละเอียด",
        style=discord.TextStyle.paragraph,
        required=False
    )

    async def on_submit(self, interaction: discord.Interaction):
        # ใช้ fetch_channel เพื่อความเสถียรหาก get_channel หาไม่พบ
        admin_channel = bot.get_channel(ADMIN_CHANNEL_ID)
        if not admin_channel:
            try:
                admin_channel = await bot.fetch_channel(ADMIN_CHANNEL_ID)
            except Exception:
                await interaction.response.send_message("ไม่พบช่องแอดมินสำหรับส่งคำปรึกษา กรุณาแจ้งผู้ดูแลระบบ", ephemeral=True)
                return

        embed = discord.Embed(
            title="คำปรึกษา CQB ใหม่!",
            description=f"จาก: {interaction.user.mention} (ID: {interaction.user.id})",
            color=discord.Color.gold()
        )
        embed.add_field(name="หัวข้อ", value=self.consult_topic.value, inline=False)
        if self.consult_details.value:
            embed.add_field(name="รายละเอียด", value=self.consult_details.value, inline=False)
        embed.set_footer(text=f"Original Channel ID: {self.original_channel_id}")

        await admin_channel.send(embed=embed, view=AdminReplyView(original_channel_id=self.original_channel_id, user_id=interaction.user.id))
        await interaction.response.send_message("ส่งคำปรึกษาของคุณไปยังแอดมินแล้วครับ! แอดมินจะตอบกลับในช่องนี้เมื่อพร้อม", ephemeral=True)

class AdminReplyView(View):
    def __init__(self, original_channel_id: int, user_id: int):
        super().__init__(timeout=None)
        self.original_channel_id = original_channel_id
        self.user_id = user_id

    @discord.ui.button(label="ตอบคำปรึกษา", style=discord.ButtonStyle.success, custom_id="admin_reply_button")
    async def admin_reply_button_callback(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(AdminReplyModal(original_channel_id=self.original_channel_id, user_id=self.user_id))

class AdminReplyModal(discord.ui.Modal, title="ตอบคำปรึกษา CQB"):
    def __init__(self, original_channel_id: int, user_id: int):
        super().__init__()
        self.original_channel_id = original_channel_id
        self.user_id = user_id

    admin_response = discord.ui.TextInput(
        label="คำตอบของคุณ",
        placeholder="พิมพ์คำตอบสำหรับคำปรึกษา CQB ที่นี่",
        style=discord.TextStyle.paragraph,
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        target_channel = bot.get_channel(self.original_channel_id)
        if not target_channel:
            try:
                target_channel = await bot.fetch_channel(self.original_channel_id)
            except Exception:
                await interaction.response.send_message("ไม่พบช่องต้นทางของคำปรึกษา ไม่สามารถตอบกลับได้", ephemeral=True)
                return

        user = bot.get_user(self.user_id)
        user_mention = user.mention if user else f"ผู้ใช้ ID: {self.user_id}"

        embed = discord.Embed(
            title="คำตอบสำหรับคำปรึกษา CQB ของคุณ",
            description=f"จากแอดมิน: {interaction.user.mention}",
            color=discord.Color.green()
        )
        embed.add_field(name="คำตอบ", value=self.admin_response.value, inline=False)
        embed.set_footer(text="หากมีคำถามเพิ่มเติม สามารถปรึกษาใหม่ได้")

        await target_channel.send(f"{user_mention}", embed=embed)
        await interaction.response.send_message("ส่งคำตอบกลับไปยังผู้ใช้แล้วครับ", ephemeral=True)

# --- ระบบคลังความรู้ CQB ---

CQB_KNOWLEDGE_CONTENT = """
**คำสั่งบุก**
- ? พร้อมไหม
- . พร้อม
- ขีดตรง ไม่พร้อม

**CQB ย่อมาจาก Close-Quarters Battle** คือ ยุทธวิธีการรบหรือการต่อสู้ในพื้นที่ระยะประชิด มักใช้ในภารกิจของทหาร ตำรวจ หรือหน่วยปฏิบัติการพิเศษ เพื่อเข้าตรวจค้น เคลียร์พื้นที่ หรือช่วยเหลือตัวประกันในบริเวณที่แคบ เช่น ภายในตัวอาคาร ห้อง ทางเดิน หรือยานพาหนะ ซึ่งมีการปะทะกันในระยะห่างกันเพียงไม่กี่เมตร

**หลักการสำคัญของยุทธวิธีนี้** จะอาศัยองค์ประกอบหลัก 3 อย่าง ได้แก่
- **ความเฉียบพลัน** (ความรวดเร็วและทำให้ศัตรูตกใจ)
- **ความเร็ว** (การเคลื่อนที่อย่างฉับไวเพื่อเข้ายึดพื้นที่)
- **ความรุนแรง** (การใช้อำนาจการยิงขั้นเด็ดขาดเพื่อให้เกิดความปลอดภัยสูงสุดแก่ผู้ปฏิบัติงาน)
"""

class CQBKnowledgeView(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="ดูคลังความรู้ CQB", style=discord.ButtonStyle.red, custom_id="cqb_knowledge_button")
    async def cqb_knowledge_button_callback(self, interaction: discord.Interaction, button: Button):
        embed = discord.Embed(
            title="📚 คลังความรู้ด้าน CQB 📚",
            description=CQB_KNOWLEDGE_CONTENT,
            color=discord.Color.dark_red()
        )
        embed.set_footer(text="ข้อมูลจากผู้เชี่ยวชาญด้าน CQB")
        await interaction.response.send_message(embed=embed, ephemeral=True)

# --- Bot Events ---

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user}')
    bot.add_view(VerifyView())
    bot.add_view(SelfRoleView())
    bot.add_view(CQBConsultView())
    bot.add_view(CQBKnowledgeView())

# --- Commands ---

@bot.command(name='send_verify_button')
@commands.has_permissions(administrator=True)
async def send_verify_button_command(ctx, channel: discord.TextChannel = None):
    if channel is None: channel = ctx.channel
    embed = discord.Embed(title="ยินดีต้อนรับสู่เซิร์ฟเวอร์!", description="กดปุ่มด้านล่างเพื่อยืนยันตัวตนและเข้าถึงช่องต่างๆ ในเซิร์ฟเวอร์", color=discord.Color.blue())
    await channel.send(embed=embed, view=VerifyView())
    await ctx.send(f"ส่งปุ่มยืนยันตัวตนไปยังช่อง {channel.mention} เรียบร้อยแล้วครับ", ephemeral=True)

@bot.command(name='send_self_role_message')
@commands.has_permissions(administrator=True)
async def send_self_role_message_command(ctx, channel: discord.TextChannel = None):
    if channel is None: channel = ctx.channel
    embed = discord.Embed(title="เลือกยศของคุณ!", description="กดปุ่มด้านล่างเพื่อรับหรือลบยศของคุณเอง")
    embed.set_footer(text="คุณสามารถเลือกยศได้หลายยศ")
    await channel.send(embed=embed, view=SelfRoleView())
    await ctx.send(f"ส่งข้อความเลือกยศไปยังช่อง {channel.mention} เรียบร้อยแล้วครับ", ephemeral=True)

@bot.command(name='send_cqb_consult_button')
@commands.has_permissions(administrator=True)
async def send_cqb_consult_button_command(ctx, channel: discord.TextChannel = None):
    if channel is None: channel = ctx.channel
    embed = discord.Embed(title="ปรึกษาผู้เชี่ยวชาญด้าน CQB", description="มีคำถามหรือต้องการคำแนะนำด้าน CQB ใช่ไหม? กดปุ่มด้านล่างเพื่อส่งคำปรึกษาของคุณ", color=discord.Color.dark_red())
    await channel.send(embed=embed, view=CQBConsultView())
    await ctx.send(f"ส่งปุ่มปรึกษา CQB ไปยังช่อง {channel.mention} เรียบร้อยแล้วครับ", ephemeral=True)

@bot.command(name='send_cqb_knowledge_button')
@commands.has_permissions(administrator=True)
async def send_cqb_knowledge_button_command(ctx, channel: discord.TextChannel = None):
    if channel is None: channel = ctx.channel
    embed = discord.Embed(title="คลังความรู้ CQB", description="กดปุ่มด้านล่างเพื่อดูข้อมูลและคำสั่งบุก CQB", color=discord.Color.dark_red())
    await channel.send(embed=embed, view=CQBKnowledgeView())
    await ctx.send(f"ส่งปุ่มคลังความรู้ CQB ไปยังช่อง {channel.mention} เรียบร้อยแล้วครับ", ephemeral=True)

if TOKEN:
    bot.run(TOKEN)
else:
    print("Error: DISCORD_BOT_TOKEN environment variable not set.")
