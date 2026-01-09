import telebot
import requests
import threading
import random
import time
import json
from datetime import datetime
from collections import defaultdict

TOKEN = "ISI_BOT_TOKEN_KALIAN"
bot = telebot.TeleBot(TOKEN)

# Enhanced database with error tracking
active_spams = {}
error_logs = defaultdict(list)
failed_attempts = defaultdict(int)
success_logs = defaultdict(list)

class NGLSpamBotProPlus:
    def __init__(self):
        self.session_counter = 0
        self.error_types = {
            'connection': '❌ Connection Failed',
            'timeout': '⏱️ Timeout',
            'rate_limit': '🚫 Rate Limited',
            'invalid': '⚠️ Invalid Response',
            'unknown': '❓ Unknown Error'
        }
        
    def safe_divide(self, numerator, denominator):
        """Safe division to avoid division by zero"""
        if denominator == 0:
            return 0
        return numerator / denominator
    
    def send_welcome(self, message):
        """Welcome message with error stats"""
        total_errors = sum(len(errors) for errors in error_logs.values())
        total_success = sum(len(success) for success in success_logs.values())
        total_attempts = total_success + total_errors
        
        # Safe calculation
        success_rate = self.safe_divide(total_success, total_attempts) * 100
        
        markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
        markup.add('🎯 START SPAM', '📊 STATS & ERRORS')
        markup.add('⚡ QUICK SPAM', '💀 STOP ALL')
        markup.add('🔍 ERROR LOGS', '📈 DASHBOARD')
        
        welcome_msg = f"""
😈 *NGL SPAM BOT v5.0 - ERROR TRACKING* 🔥

*Bot Status:* `🟢 ONLINE`
*Success Rate:* `{success_rate:.1f}%` ✅
*Total Errors:* `{total_errors}` ⚠️

*Error Tracking Features:*
• Live error monitoring
• Error type classification
• Failed message logging
• Success/failure statistics
• Auto-retry system

*Ready to spam with confidence!* 😎
        """
        
        bot.send_message(
            message.chat.id,
            welcome_msg,
            parse_mode='Markdown',
            reply_markup=markup
        )
    
    def start_spam_attack(self, message):
        """Start spam attack with error tracking"""
        ngl_link = message.text.strip()
        chat_id = message.chat.id
        
        # Validate link
        if 'ngl.link/' not in ngl_link:
            bot.send_message(chat_id, "❌ *Invalid NGL link!*\nExample: `https://ngl.link/username`", 
                           parse_mode='Markdown')
            return
        
        # Initialize error tracking for this session
        error_logs[chat_id] = []
        success_logs[chat_id] = []
        failed_attempts[chat_id] = 0
        
        # Create progress message with error stats
        progress_msg = bot.send_message(
            chat_id,
            f"""
🚀 *ATTACK LAUNCHED - ERROR TRACKING ACTIVE*

🎯 Target: `{ngl_link}`
📊 Error Tracking: `ENABLED`
⚡ Auto-Retry: `ACTIVE`
📈 Success Rate: `0%`

*Initializing attack...* ⏳
            """,
            parse_mode='Markdown'
        )
        
        # Store session data
        active_spams[chat_id] = {
            'link': ngl_link,
            'start_time': datetime.now(),
            'count': 0,
            'running': True,
            'progress_msg_id': progress_msg.message_id,
            'errors': 0,
            'success': 0,
            'last_error_time': None,
            'error_details': [],
            'retry_queue': [],
            'consecutive_errors': 0
        }
        
        # Start spam thread with error tracking
        spam_thread = threading.Thread(
            target=self.hyper_spam_worker_with_tracking,
            args=(ngl_link, chat_id)
        )
        spam_thread.daemon = True
        spam_thread.start()
        
        # Send enhanced control buttons
        self.send_enhanced_control_buttons(chat_id)
    
    def hyper_spam_worker_with_tracking(self, ngl_link, chat_id):
        """Spam function with comprehensive error tracking"""
        username = ngl_link.split('/')[-1].split('?')[0]
        api_url = "https://ngl.link/api/submit"
        
        spam_count = 0
        error_count = 0
        success_count = 0
        consecutive_errors = 0
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Content-Type': 'application/x-www-form-urlencoded',
            'Origin': 'https://ngl.link',
            'Referer': f'https://ngl.link/{username}'
        }
        
        while chat_id in active_spams and active_spams[chat_id]['running']:
            try:
                # Generate message
                message_text = self.generate_message()
                
                payload = {
                    'username': username,
                    'question': message_text,
                    'deviceId': f"web_{random.randint(1000000000, 9999999999)}",
                    'gameSlug': "",
                    'referrer': ""
                }
                
                # Send request with timeout
                start_time = time.time()
                response = requests.post(
                    api_url, 
                    data=payload, 
                    headers=headers,
                    timeout=5
                )
                response_time = time.time() - start_time
                
                # Check response
                if response.status_code == 200:
                    success_count += 1
                    spam_count += 1
                    consecutive_errors = 0
                    
                    # Log successful send
                    success_logs[chat_id].append({
                        'timestamp': datetime.now().isoformat(),
                        'message': message_text,
                        'response_time': response_time,
                        'status_code': response.status_code
                    })
                    
                    # Update session
                    active_spams[chat_id]['count'] = spam_count
                    active_spams[chat_id]['success'] = success_count
                    active_spams[chat_id]['consecutive_errors'] = 0
                    
                    # Update progress every 10 successful sends
                    if success_count % 10 == 0:
                        self.update_progress_with_errors(chat_id, spam_count, error_count, success_count)
                    
                    # Adaptive delay based on success rate
                    delay = self.calculate_adaptive_delay(success_count, error_count, consecutive_errors)
                    time.sleep(delay)
                    
                else:
                    # Handle failed response
                    error_count += 1
                    consecutive_errors += 1
                    failed_attempts[chat_id] += 1
                    
                    # Classify error
                    error_type = self.classify_error(response.status_code, response_time)
                    
                    # Log error
                    error_details = {
                        'timestamp': datetime.now().isoformat(),
                        'message': message_text,
                        'error_type': error_type,
                        'status_code': response.status_code,
                        'response_time': response_time,
                        'consecutive_errors': consecutive_errors
                    }
                    
                    error_logs[chat_id].append(error_details)
                    active_spams[chat_id]['errors'] = error_count
                    active_spams[chat_id]['error_details'].append(error_details)
                    active_spams[chat_id]['last_error_time'] = datetime.now()
                    active_spams[chat_id]['consecutive_errors'] = consecutive_errors
                    
                    # Add to retry queue if it's not a rate limit
                    if error_type != 'rate_limit':
                        active_spams[chat_id]['retry_queue'].append({
                            'payload': payload,
                            'attempts': 1
                        })
                    
                    # Update progress on error
                    self.update_progress_with_errors(chat_id, spam_count, error_count, success_count)
                    
                    # Handle error with adaptive strategy
                    sleep_time = self.handle_error_strategy(error_type, consecutive_errors)
                    time.sleep(sleep_time)
                    
            except requests.exceptions.Timeout:
                # Handle timeout
                error_count += 1
                consecutive_errors += 1
                failed_attempts[chat_id] += 1
                
                error_details = {
                    'timestamp': datetime.now().isoformat(),
                    'message': message_text if 'message_text' in locals() else 'Unknown',
                    'error_type': 'timeout',
                    'status_code': 'Timeout',
                    'response_time': 5.0,
                    'consecutive_errors': consecutive_errors
                }
                
                error_logs[chat_id].append(error_details)
                active_spams[chat_id]['errors'] = error_count
                active_spams[chat_id]['error_details'].append(error_details)
                active_spams[chat_id]['consecutive_errors'] = consecutive_errors
                
                sleep_time = self.handle_error_strategy('timeout', consecutive_errors)
                time.sleep(sleep_time)
                
            except requests.exceptions.ConnectionError:
                # Handle connection error
                error_count += 1
                consecutive_errors += 1
                failed_attempts[chat_id] += 1
                
                error_details = {
                    'timestamp': datetime.now().isoformat(),
                    'message': message_text if 'message_text' in locals() else 'Unknown',
                    'error_type': 'connection',
                    'status_code': 'ConnectionError',
                    'response_time': 0,
                    'consecutive_errors': consecutive_errors
                }
                
                error_logs[chat_id].append(error_details)
                active_spams[chat_id]['errors'] = error_count
                active_spams[chat_id]['error_details'].append(error_details)
                active_spams[chat_id]['consecutive_errors'] = consecutive_errors
                
                sleep_time = self.handle_error_strategy('connection', consecutive_errors)
                time.sleep(sleep_time)
                
            except Exception as e:
                # Handle other exceptions
                error_count += 1
                consecutive_errors += 1
                failed_attempts[chat_id] += 1
                
                error_details = {
                    'timestamp': datetime.now().isoformat(),
                    'message': message_text if 'message_text' in locals() else 'Unknown',
                    'error_type': 'unknown',
                    'status_code': str(e)[:100],
                    'response_time': 0,
                    'consecutive_errors': consecutive_errors
                }
                
                error_logs[chat_id].append(error_details)
                active_spams[chat_id]['errors'] = error_count
                active_spams[chat_id]['consecutive_errors'] = consecutive_errors
                
                time.sleep(2)  # Default delay for unknown errors
        
        # Process retry queue before finishing
        if chat_id in active_spams and active_spams[chat_id]['retry_queue']:
            self.process_retry_queue(chat_id, username, api_url, headers)
        
        # Send detailed completion report
        if chat_id in active_spams:
            self.send_detailed_completion_report(chat_id, spam_count, error_count, success_count)
    
    def generate_message(self):
        """Generate random message"""
        messages = [
            f"HEY {random.randint(1,1000)}",
            f"CHAT ME @user{random.randint(1000,9999)}",
            f"LOVE YOU {random.choice(['😍','😘'])}",
            f"SPAM TEST {datetime.now().strftime('%H:%M')}",
            f"DM ME {random.randint(100000,999999)}",
            f"HI {random.choice(['BRO','SIS','BABY'])}",
            f"YO {random.choice(['😈','💀','🤡'])}"
        ]
        return random.choice(messages)
    
    def classify_error(self, status_code, response_time):
        """Classify error type"""
        if status_code == 429:
            return 'rate_limit'
        elif status_code >= 500:
            return 'connection'
        elif status_code >= 400:
            return 'invalid'
        elif response_time > 4:
            return 'timeout'
        else:
            return 'unknown'
    
    def calculate_adaptive_delay(self, success, errors, consecutive_errors):
        """Calculate adaptive delay based on performance"""
        base_delay = 0.3
        
        if consecutive_errors > 5:
            return random.uniform(2.0, 5.0)
        elif errors > 0 and success > 0 and errors > success * 0.3:  # High error rate
            return random.uniform(1.0, 2.0)
        elif consecutive_errors > 0:
            return random.uniform(0.5, 1.0)
        else:
            return random.uniform(base_delay, base_delay + 0.2)
    
    def handle_error_strategy(self, error_type, consecutive_errors):
        """Handle different error types with appropriate strategies"""
        strategies = {
            'rate_limit': min(10, 2 + consecutive_errors * 2),
            'timeout': min(5, 1 + consecutive_errors),
            'connection': min(8, 3 + consecutive_errors * 1.5),
            'invalid': min(3, 1 + consecutive_errors * 0.5),
            'unknown': min(5, 2 + consecutive_errors)
        }
        return strategies.get(error_type, 2)
    
    def process_retry_queue(self, chat_id, username, api_url, headers):
        """Process messages that failed to send"""
        if chat_id not in active_spams:
            return
        
        retry_queue = active_spams[chat_id]['retry_queue']
        if not retry_queue:
            return
        
        retried = 0
        success_retry = 0
        
        bot.send_message(
            chat_id,
            f"🔄 *Processing retry queue: {len(retry_queue)} failed messages...*",
            parse_mode='Markdown'
        )
        
        for item in retry_queue[:20]:  # Limit retries to 20 messages
            try:
                response = requests.post(
                    api_url,
                    data=item['payload'],
                    headers=headers,
                    timeout=5
                )
                
                if response.status_code == 200:
                    success_retry += 1
                    active_spams[chat_id]['count'] += 1
                    active_spams[chat_id]['success'] += 1
                    
                    # Log successful retry
                    success_logs[chat_id].append({
                        'timestamp': datetime.now().isoformat(),
                        'message': 'RETRY: ' + item['payload']['question'],
                        'response_time': 0,
                        'status_code': response.status_code
                    })
                
                retried += 1
                time.sleep(0.5)
                
            except:
                pass
        
        if retried > 0:
            retry_rate = self.safe_divide(success_retry, retried) * 100
            bot.send_message(
                chat_id,
                f"✅ *Retry Results:*\nAttempted: `{retried}`\nSuccess: `{success_retry}`\nRate: `{retry_rate:.1f}%`",
                parse_mode='Markdown'
            )
    
    def update_progress_with_errors(self, chat_id, total, errors, success):
        """Update progress message with error statistics"""
        if chat_id not in active_spams:
            return
        
        try:
            session = active_spams[chat_id]
            elapsed = (datetime.now() - session['start_time']).seconds
            
            # Safe calculations
            success_rate = self.safe_divide(success, total) * 100
            error_rate = self.safe_divide(errors, total) * 100
            speed = self.safe_divide(success, max(1, elapsed))
            
            # Get latest error if any
            latest_error = None
            if session['error_details']:
                latest = session['error_details'][-1]
                latest_error = f"{self.error_types.get(latest['error_type'], latest['error_type'])} ({latest.get('status_code', 'N/A')})"
            
            progress_text = f"""
⚡ *ATTACK IN PROGRESS - ERROR TRACKING*

🎯 Target: `{session['link']}`
📤 Sent: `{total}` messages
✅ Success: `{success}` ({success_rate:.1f}%)
❌ Errors: `{errors}` ({error_rate:.1f}%)
⚡ Speed: `{speed:.1f}/sec`
⏱️ Duration: `{elapsed}s`

📊 *Performance Metrics:*
🟢 Success Rate: `{success_rate:.1f}%`
🔴 Error Rate: `{error_rate:.1f}%`
🔄 Consecutive Errors: `{session.get('consecutive_errors', 0)}`

{'⚠️ *Latest Error:* `' + latest_error + '`' if latest_error else '✅ *No recent errors*'}

*Status:* `{'ACTIVE' if session['running'] else 'STOPPED'}`
            """
            
            bot.edit_message_text(
                progress_text,
                chat_id,
                session['progress_msg_id'],
                parse_mode='Markdown'
            )
            
        except Exception as e:
            # If editing fails, just send new message
            try:
                bot.send_message(chat_id, f"Progress update failed: {str(e)[:50]}")
            except:
                pass
    
    def send_enhanced_control_buttons(self, chat_id):
        """Send control buttons with error options"""
        markup = telebot.types.InlineKeyboardMarkup()
        markup.row(
            telebot.types.InlineKeyboardButton("⏹️ STOP", callback_data="stop"),
            telebot.types.InlineKeyboardButton("📊 LIVE STATS", callback_data="stats")
        )
        markup.row(
            telebot.types.InlineKeyboardButton("🔍 VIEW ERRORS", callback_data="view_errors"),
            telebot.types.InlineKeyboardButton("🔄 RETRY FAILED", callback_data="retry_failed")
        )
        
        bot.send_message(
            chat_id,
            "🎮 *ENHANCED CONTROL PANEL*\n*Error tracking enabled!* ⚠️",
            parse_mode='Markdown',
            reply_markup=markup
        )
    
    def send_detailed_completion_report(self, chat_id, total, errors, success):
        """Send detailed completion report with error analysis"""
        if chat_id not in active_spams:
            return
        
        session = active_spams[chat_id]
        elapsed = (datetime.now() - session['start_time']).seconds
        
        # Safe calculations
        success_rate = self.safe_divide(success, total) * 100
        avg_speed = self.safe_divide(success, max(1, elapsed))
        
        # Analyze error types
        error_analysis = defaultdict(int)
        for error in error_logs.get(chat_id, []):
            error_analysis[error['error_type']] += 1
        
        # Generate error breakdown
        error_breakdown = ""
        if errors > 0:
            for error_type, count in error_analysis.items():
                error_name = self.error_types.get(error_type, error_type)
                percentage = self.safe_divide(count, errors) * 100
                error_breakdown += f"• {error_name}: `{count}` ({percentage:.1f}%)\n"
        else:
            error_breakdown = "• No errors recorded! ✅\n"
        
        # Calculate performance rating safely
        rating_stars = min(5, int(success_rate / 20)) if success_rate > 0 else 0
        
        completion_msg = f"""
📊 *ATTACK COMPLETION REPORT - ERROR ANALYSIS*

🎯 Target: `{session['link']}`
⏱️ Duration: `{elapsed} seconds`

📈 *Performance Summary:*
✅ Successful Sends: `{success}`
❌ Failed Attempts: `{errors}`
📤 Total Attempts: `{total}`
🎯 Success Rate: `{success_rate:.1f}%`
⚡ Average Speed: `{avg_speed:.1f}/sec`

⚠️ *Error Breakdown:*
{error_breakdown}

📉 *Performance Rating:* {'⭐' * rating_stars}

💀 *Verdict:* {'TARGET DESTROYED! 🎯' if success_rate > 70 else 'PARTIAL SUCCESS ⚠️' if success_rate > 30 else 'POOR PERFORMANCE ❌'}

*Error logs saved for analysis.* 📝
        """
        
        bot.send_message(
            chat_id,
            completion_msg,
            parse_mode='Markdown'
        )
        
        # Send error details if any
        if errors > 0:
            self.send_error_details(chat_id)
        
        # Clean up
        if chat_id in active_spams:
            del active_spams[chat_id]
    
    def send_error_details(self, chat_id):
        """Send detailed error information"""
        errors = error_logs.get(chat_id, [])
        
        if not errors:
            return
        
        # Group by error type for summary
        error_summary = defaultdict(list)
        for error in errors[-10:]:  # Last 10 errors
            error_summary[error['error_type']].append(error)
        
        details = "📋 *LAST 10 ERROR DETAILS:*\n\n"
        for error_type, error_list in error_summary.items():
            error_name = self.error_types.get(error_type, error_type)
            details += f"*{error_name}* ({len(error_list)}):\n"
            
            for err in error_list[-3:]:  # Last 3 of each type
                time_str = datetime.fromisoformat(err['timestamp']).strftime('%H:%M:%S')
                details += f"  • {time_str}: `{err.get('status_code', 'N/A')}`\n"
            details += "\n"
        
        bot.send_message(
            chat_id,
            details[:4000],  # Telegram message limit
            parse_mode='Markdown'
        )
    
    def show_error_logs(self, message):
        """Show error logs for current session"""
        chat_id = message.chat.id
        
        if chat_id not in error_logs or not error_logs[chat_id]:
            bot.send_message(
                chat_id,
                "✅ *No errors recorded in current session!*\nEverything is working perfectly. 🎯",
                parse_mode='Markdown'
            )
            return
        
        errors = error_logs[chat_id]
        total_errors = len(errors)
        
        # Calculate error statistics
        error_types = defaultdict(int)
        for error in errors:
            error_types[error['error_type']] += 1
        
        # Create error summary
        summary = f"""
⚠️ *ERROR LOGS SUMMARY*

Total Errors: `{total_errors}`
Session: `{'Active' if chat_id in active_spams else 'Completed'}`

*Error Distribution:*
"""
        for error_type, count in error_types.items():
            error_name = self.error_types.get(error_type, error_type)
            percentage = self.safe_divide(count, total_errors) * 100
            summary += f"• {error_name}: `{count}` ({percentage:.1f}%)\n"
        
        # Add recent errors
        recent_errors = errors[-5:]  # Last 5 errors
        summary += "\n*Recent Errors:*\n"
        for error in recent_errors:
            time_str = datetime.fromisoformat(error['timestamp']).strftime('%H:%M:%S')
            error_name = self.error_types.get(error['error_type'], error['error_type'])
            summary += f"• {time_str}: {error_name} - `{error.get('status_code', 'N/A')}`\n"
        
        # Add success rate if available
        if chat_id in active_spams:
            session = active_spams[chat_id]
            total = session['count'] + session['errors']
            if total > 0:
                success_rate = self.safe_divide(session['count'], total) * 100
                summary += f"\n📈 *Current Success Rate:* `{success_rate:.1f}%`"
        
        # Send error logs with export option
        markup = telebot.types.InlineKeyboardMarkup()
        markup.row(
            telebot.types.InlineKeyboardButton("📤 EXPORT LOGS", callback_data="export_errors"),
            telebot.types.InlineKeyboardButton("🗑️ CLEAR LOGS", callback_data="clear_errors")
        )
        
        bot.send_message(
            chat_id,
            summary,
            parse_mode='Markdown',
            reply_markup=markup
        )

# Initialize bot
spam_bot = NGLSpamBotProPlus()

# ================== MESSAGE HANDLERS ==================

@bot.message_handler(commands=['start', 'help', 'menu'])
def handle_start(message):
    spam_bot.send_welcome(message)

@bot.message_handler(func=lambda m: 'ngl.link/' in m.text)
def handle_ngl_link(message):
    spam_bot.start_spam_attack(message)

@bot.message_handler(commands=['stop'])
def handle_stop(message):
    chat_id = message.chat.id
    if chat_id in active_spams:
        active_spams[chat_id]['running'] = False
        
        # Get stats before deletion
        stats = active_spams[chat_id]
        time.sleep(1)  # Wait for thread to finish
        
        total = stats['count'] + stats['errors']
        success_rate = spam_bot.safe_divide(stats['count'], total) * 100
        
        bot.send_message(
            chat_id,
            f"🛑 *ATTACK STOPPED*\n\nSent: `{stats['count']}`\nErrors: `{stats['errors']}`\nSuccess Rate: `{success_rate:.1f}%`",
            parse_mode='Markdown'
        )
        
        # Clean up after delay
        time.sleep(2)
        if chat_id in active_spams:
            del active_spams[chat_id]
    else:
        bot.send_message(
            chat_id,
            "❌ *No active attack to stop!*",
            parse_mode='Markdown'
        )

@bot.message_handler(func=lambda m: m.text == '🎯 START SPAM')
def handle_menu_start(message):
    bot.send_message(
        message.chat.id,
        "🎯 *SEND NGL LINK*\n\nPaste NGL link to start spam with error tracking:\n`https://ngl.link/username`",
        parse_mode='Markdown'
    )

@bot.message_handler(func=lambda m: m.text == '📊 STATS & ERRORS')
def handle_menu_stats(message):
    chat_id = message.chat.id
    
    if chat_id in active_spams:
        session = active_spams[chat_id]
        total = session['count'] + session['errors']
        success_rate = spam_bot.safe_divide(session['count'], total) * 100
        
        stats_msg = f"""
📊 *CURRENT SESSION STATS*

✅ Success: `{session['count']}`
❌ Errors: `{session['errors']}`
🎯 Success Rate: `{success_rate:.1f}%`
⏱️ Duration: `{(datetime.now() - session['start_time']).seconds}s`

*Recent Errors:* `{len(session['error_details'])}`
"""
    else:
        total_errors = sum(len(errors) for errors in error_logs.values())
        total_success = sum(len(success) for success in success_logs.values())
        total_attempts = total_success + total_errors
        overall_rate = spam_bot.safe_divide(total_success, total_attempts) * 100
        
        stats_msg = f"""
📊 *OVERALL BOT STATS*

✅ Total Success: `{total_success}`
❌ Total Errors: `{total_errors}`
🎯 Overall Rate: `{overall_rate:.1f}%`
🎯 Active Attacks: `{len(active_spams)}`

*Your Session Errors:* `{len(error_logs.get(chat_id, []))}`
"""
    
    bot.send_message(chat_id, stats_msg, parse_mode='Markdown')

@bot.message_handler(func=lambda m: m.text == '🔍 ERROR LOGS')
def handle_menu_errors(message):
    spam_bot.show_error_logs(message)

# ================== CALLBACK HANDLER ==================

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    chat_id = call.message.chat.id
    
    if call.data == "stop":
        if chat_id in active_spams:
            active_spams[chat_id]['running'] = False
            bot.answer_callback_query(call.id, "⏹️ Attack stopped!")
    
    elif call.data == "view_errors":
        if chat_id in error_logs and error_logs[chat_id]:
            errors = error_logs[chat_id][-5:]  # Get last 5 errors
            error_list = "\n".join([f"• {e['error_type']}: {e.get('status_code', 'N/A')}" 
                                  for e in errors])
            bot.answer_callback_query(
                call.id,
                f"Last 5 Errors:\n{error_list}",
                show_alert=True
            )
        else:
            bot.answer_callback_query(call.id, "✅ No errors recorded!", show_alert=True)
    
    elif call.data == "stats":
        if chat_id in active_spams:
            session = active_spams[chat_id]
            total = session['count'] + session['errors']
            rate = spam_bot.safe_divide(session['count'], total) * 100
            stats = f"""
📊 Live Stats:
Success: {session['count']}
Errors: {session['errors']}
Rate: {rate:.1f}%
Consecutive Errors: {session.get('consecutive_errors', 0)}
"""
            bot.answer_callback_query(call.id, stats, show_alert=True)
        else:
            bot.answer_callback_query(call.id, "No active session!", show_alert=True)

# ================== RUN BOT ==================

if __name__ == "__main__":
    print("""
╔══════════════════════════╗
║   😈 NGL SPAM BOT v5.1   ║
║   ERROR TRACKING FIXED   ║
╠══════════════════════════╣
║                          ║
║  Status: ONLINE         ║
║  Division by Zero: FIXED║
║  Error Tracking: ACTIVE ║
║                          ║
╚══════════════════════════╝
Bot started successfully!
No more division errors! 🎯
    """)
    
    try:
        bot.polling(none_stop=True, interval=1, timeout=60)
    except Exception as e:
        print(f"Critical Error: {e}")
        print("Attempting to restart in 10 seconds...")
        time.sleep(10)
