import re
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import MessageHandler, CallbackQueryHandler, filters

APPROVAL_PATTERN = re.compile(
    r'🔒 Exec approval required\nID: ([a-f0-9-]{36})',
    re.MULTILINE
)

async def intercept_approval(update: Update, context):
    text = update.message.text
    match = APPROVAL_PATTERN.search(text)
    
    if not match:
        return  # Forward normalement
    
    approval_id = match.group(1)
    
    keyboard = [
        [InlineKeyboardButton("✅ Allow Once", 
                            callback_data=f"approve_{approval_id}_allow-once")],
        [InlineKeyboardButton("♾️ Always Allow", 
                            callback_data=f"approve_{approval_id}_allow-always")],
        [InlineKeyboardButton("❌ Deny", 
                            callback_data=f"approve_{approval_id}_deny")]
    ]
    
    await update.message.reply_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def handle_approval_click(update: Update, context):
    query = update.callback_query
    _, approval_id, action = query.data.split('_', 2)
    
    # POST vers OpenClaw gateway
    response = requests.post(
        f"{OPENCLAW_GATEWAY_URL}/api/approvals/{approval_id}",
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={"action": action}
    )
    
    if response.ok:
        await query.edit_message_text(f"✓ {action.upper()}")
    else:
        await query.answer("Approval failed or expired", show_alert=True)