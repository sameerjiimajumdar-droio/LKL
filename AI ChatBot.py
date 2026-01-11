import os
import logging
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
from telegram.constants import ParseMode

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot Configuration
BOT_TOKEN = "8533346196:AAHI6wMs1ga6wMrtLbhEvdPozjSx_6KaV0U"
API_URL = "https://apichatbotrax.vercel.app/api/ask"

# Channel Information
CHANNEL_USERNAME_1 = "@Owner_By_Rose"  # Without @
CHANNEL_USERNAME_2 = "@Rose_X_Files"  # Without @
CHANNEL_LINK_1 = "https://t.me/Owner_By_Rose"
CHANNEL_LINK_2 = "https://t.me/Rose_X_Files"
DEVELOPER_CONTACT = "@h4ck3rspybot"

# Welcome Photo
WELCOME_PHOTO = "https://i.ibb.co/NnsHbxb8/Ag-ACAg-UAAxk-BAAM-a-O-ks-Wahgns5-Fdol-Wl-UL01pz-HMAAp-QMaxt-Dm3l-XDLx-Jye-W1hp8-BAAMCAAN5-AAM2-BA.jpg"

class AIChatBot:
    def __init__(self, api_url):
        self.api_url = api_url
    
    async def get_ai_response(self, prompt: str, role: str = None) -> str:
        """
        Get response from TraxDinosaur AI API
        """
        try:
            payload = {
                "prompt": prompt,
                "role": role
            }
            
            if role is None:
                payload.pop('role', None)
            
            response = requests.post(
                self.api_url,
                json=payload,
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('response', 'Sorry, I could not generate a response.')
            else:
                return f"API Error: {response.status_code}"
                
        except Exception as e:
            logger.error(f"Error calling AI API: {e}")
            return "Sorry, I encountered an error while processing your request."

# Initialize AI bot
ai_bot = AIChatBot(API_URL)

async def check_channel_membership(application, user_id):
    """
    Check if user is member of required channels
    """
    try:
        # Check first channel
        member1 = await application.bot.get_chat_member(CHANNEL_USERNAME_1, user_id)
        # Check second channel  
        member2 = await application.bot.get_chat_member(CHANNEL_USERNAME_2, user_id)
        
        return member1.status in ['member', 'administrator', 'creator'] and \
               member2.status in ['member', 'administrator', 'creator']
    except Exception as e:
        logger.error(f"Error checking channel membership: {e}")
        return False

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle /start command with channel verification
    """
    user_id = update.effective_user.id
    
    # Check if user is member of channels
    is_member = await check_channel_membership(context.application, user_id)
    
    if not is_member:
        # Show join channel message
        keyboard = [
            [InlineKeyboardButton("📢 Join Channel 1", url=CHANNEL_LINK_1)],
            [InlineKeyboardButton("📢 Join Channel 2", url=CHANNEL_LINK_2)],
            [InlineKeyboardButton("✅ I've Joined", callback_data="check_membership")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            f"🎯 **Welcome to AI ChatBot!**\n\n"
            f"To use this amazing AI bot, please join our channels first:\n\n"
            f"📢 **Required Channels:**\n"
            f"• {CHANNEL_USERNAME_1}\n"
            f"• {CHANNEL_USERNAME_2}\n\n"
            f"After joining, click the **'I've Joined'** button below to verify!",
            reply_markup=reply_markup,
            parse_mode=ParseMode.MARKDOWN
        )
        return
    
    # User is member, show welcome message
    await show_welcome_message(update, context)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle button callbacks
    """
    query = update.callback_query
    await query.answer()
    
    if query.data == "check_membership":
        user_id = query.from_user.id
        
        # Check membership again
        is_member = await check_channel_membership(context.application, user_id)
        
        if is_member:
            await query.edit_message_text(
                "✅ **Verification Successful!**\n\n"
                "Thank you for joining our channels! Now you can enjoy the full features of our AI bot.",
                parse_mode=ParseMode.MARKDOWN
            )
            await show_welcome_message_from_callback(query, context)
        else:
            keyboard = [
                [InlineKeyboardButton("📢 Join Channel 1", url=CHANNEL_LINK_1)],
                [InlineKeyboardButton("📢 Join Channel 2", url=CHANNEL_LINK_2)],
                [InlineKeyboardButton("🔁 Check Again", callback_data="check_membership")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(
                "❌ **You haven't joined all channels yet!**\n\n"
                "Please make sure you've joined both channels and try again.",
                reply_markup=reply_markup,
                parse_mode=ParseMode.MARKDOWN
            )

async def show_welcome_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Show welcome message with photo and instructions
    """
    welcome_text = f"""
🌟 **Welcome to Advanced AI ChatBot!** 🌟

🤖 **I'm your intelligent AI assistant** powered by advanced technology.

📝 **How to use me:**
• Simply send me any question or message
• I'll provide detailed, intelligent responses
• You can ask about anything - technology, science, daily life, etc.

🎭 **Special Features:**
• Use `/role <role>` to make me respond as specific characters
• Use `/clear_role` to reset to normal mode

💡 **Examples of what you can ask:**
• "Explain quantum computing"
• "Write a poem about nature" 
• "Help me with coding problems"
• "Tell me a joke"

🔧 **Developer Contact:** {DEVELOPER_CONTACT}

🚀 **Send me your first question now!** I'm ready to help! ✨
    """
    
    # Send photo first
    await update.message.reply_photo(
        photo=WELCOME_PHOTO,
        caption="🎉 **Your AI Journey Starts Here!** 🎉"
    )
    
    # Send welcome message
    await update.message.reply_text(
        welcome_text,
        parse_mode=ParseMode.MARKDOWN,
        disable_web_page_preview=True
    )

async def show_welcome_message_from_callback(query, context: ContextTypes.DEFAULT_TYPE):
    """
    Show welcome message from callback query
    """
    welcome_text = f"""
🌟 **Welcome to Advanced AI ChatBot!** 🌟

🤖 **I'm your intelligent AI assistant** powered by advanced technology.

📝 **How to use me:**
• Simply send me any question or message
• I'll provide detailed, intelligent responses
• You can ask about anything - technology, science, daily life, etc.

🎭 **Special Features:**
• Use `/role <role>` to make me respond as specific characters
• Use `/clear_role` to reset to normal mode

💡 **Examples of what you can ask:**
• "Explain quantum computing"
• "Write a poem about nature" 
• "Help me with coding problems"
• "Tell me a joke"

🔧 **Developer Contact:** {DEVELOPER_CONTACT}

🚀 **Send me your first question now!** I'm ready to help! ✨
    """
    
    # Send photo first
    await query.message.reply_photo(
        photo=WELCOME_PHOTO,
        caption="🎉 **Your AI Journey Starts Here!** 🎉"
    )
    
    # Send welcome message
    await query.message.reply_text(
        welcome_text,
        parse_mode=ParseMode.MARKDOWN,
        disable_web_page_preview=True
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send help message"""
    user_id = update.effective_user.id
    
    # Check membership
    is_member = await check_channel_membership(context.application, user_id)
    if not is_member:
        await update.message.reply_text("❌ Please join our channels first using /start command.")
        return
    
    help_text = f"""
📖 **Advanced AI Bot Help Guide**

🤖 **Basic Usage:**
Just send any message and I'll respond intelligently!

🎭 **Role Playing:**
• `/role Scientist` - I'll respond as a scientist
• `/role Comedian` - For funny responses  
• `/role Writer` - Creative writing help
• `/clear_role` - Reset to normal mode

🔧 **Other Commands:**
• `/start` - Start the bot
• `/help` - This help message

💡 **Pro Tips:**
• Be specific with your questions for better answers
• You can ask follow-up questions
• I remember our conversation context

📢 **Channels to Join:**
{CHANNEL_USERNAME_1}
{CHANNEL_USERNAME_2}

👨‍💻 **Developer:** {DEVELOPER_CONTACT}

**Ready to explore? Send me your question!** 🚀
    """
    
    await update.message.reply_text(
        help_text,
        parse_mode=ParseMode.MARKDOWN,
        disable_web_page_preview=True
    )

async def set_role_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Set AI role"""
    user_id = update.effective_user.id
    
    # Check membership
    is_member = await check_channel_membership(context.application, user_id)
    if not is_member:
        await update.message.reply_text("❌ Please join our channels first using /start command.")
        return
    
    if not context.args:
        await update.message.reply_text(
            "Please specify a role. Example: `/role Scientist`\n\n"
            "Popular roles: Scientist, Doctor, Teacher, Comedian, Writer, Programmer",
            parse_mode=ParseMode.MARKDOWN
        )
        return
    
    role = ' '.join(context.args)
    context.user_data['role'] = role
    
    await update.message.reply_text(
        f"🎭 **Role set to:** {role}\n\n"
        f"Now I'll respond as a {role}. Use `/clear_role` to remove this role.",
        parse_mode=ParseMode.MARKDOWN
    )

async def clear_role_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Clear current role"""
    user_id = update.effective_user.id
    
    # Check membership
    is_member = await check_channel_membership(context.application, user_id)
    if not is_member:
        await update.message.reply_text("❌ Please join our channels first using /start command.")
        return
    
    if 'role' in context.user_data:
        removed_role = context.user_data.pop('role')
        await update.message.reply_text(f"✅ Role '{removed_role}' has been cleared. I'll now respond normally.")
    else:
        await update.message.reply_text("No role was set. I'm already responding normally.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle normal text messages"""
    user_id = update.effective_user.id
    user_message = update.message.text
    
    # Check membership
    is_member = await check_channel_membership(context.application, user_id)
    if not is_member:
        await update.message.reply_text("❌ Please join our channels first using /start command.")
        return
    
    # Don't process empty messages
    if not user_message.strip():
        return
    
    # Send typing action
    await update.message.chat.send_action(action="typing")
    
    # Get user's role preference
    role = context.user_data.get('role')
    
    # Get AI response
    response = await ai_bot.get_ai_response(user_message, role)
    
    # Format response
    final_response = response
    if role:
        final_response = f"**🎭 As {role}:**\n{response}"
    
    # Send response
    await update.message.reply_text(
        final_response,
        parse_mode=ParseMode.MARKDOWN,
        disable_web_page_preview=True
    )

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors"""
    logger.error(f"Update {update} caused error {context.error}")
    
    if update and update.message:
        await update.message.reply_text(
            "❌ Sorry, I encountered an error processing your request. Please try again."
        )

def main():
    """Start the bot"""
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("role", set_role_command))
    application.add_handler(CommandHandler("clear_role", clear_role_command))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Add error handler
    application.add_error_handler(error_handler)
    
    # Start the bot
    print("🤖 Advanced AI ChatBot is running...")
    print("📢 Channel Verification: Enabled")
    print("🎭 Role Playing: Enabled") 
    print("🚀 Bot is ready!")
    print("Press Ctrl+C to stop")
    
    application.run_polling()

if __name__ == '__main__':
    main()