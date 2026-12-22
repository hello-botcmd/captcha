STRINGS = {
    "welcome": "Welcome, {name}! \U0001F44B\nI'm your support assistant. Pick an option below.",
    "menu_support": "\U0001F6DF Support",
    "menu_language": "\U0001F310 Language",
    "menu_help": "\u2753 Help",
    "menu_channel": "\U0001F4E2 Channel",
    "menu_group": "\U0001F4AC Group",
    "menu_owner": "\U0001F6E1 Owner Controls",
    "back": "\u2B05\uFE0F Back",

    "support_title": "Support — choose an action:",
    "raise_ticket": "\U0001F4DD Raise a ticket",
    "my_tickets": "\U0001F4C2 My tickets",

    "ticket_type_title": "What is the issue about?",
    "type_mute_ban": "\U0001F528 Mute / Ban",
    "type_fraud_scam": "\U0001F6A8 Fraud / Scam",
    "type_other": "\U0001F4CE Other",

    "explain_issue": "Please explain the issue in detail. Send it as a single message.",
    "ticket_created": "\u2705 Ticket {ticket_id} created.\nAn admin will review it shortly.",
    "active_ticket_exists": "You already have an open ticket ({ticket_id}). Wait for it to be resolved, or check My tickets.",
    "empty_tickets": "You have no tickets yet.",
    "tickets_title": "Your tickets:",

    "status_pending": "Pending",
    "status_open": "Open",
    "status_solved": "Solved",
    "status_rejected": "Rejected",
    "btn_solved": "\u2705 {tid} — {type} — solved",
    "btn_unsolved": "\U0001F534 {tid} — {type} — {status}",

    "ticket_detail": "Ticket {tid}\n\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\nIssue: {type}\nStatus: {status}\nRaised: {raised}\nSolved: {solved}\nDescription:\n{desc}",

    "language_title": "Choose your language:",
    "lang_en": "\U0001F1EC\U0001F1E7 English",
    "lang_hi": "\U0001F1EE\U0001F1F3 \u0939\u093F\u0902\u0926\u0940",
    "lang_set": "Language set.",

    "help_title": "\U0001F4D6 Help",
    "help_body": (
        "Commands:\n"
        "/start \u2014 main menu\n"
        "/help \u2014 this message\n"
        "/cancel \u2014 cancel current flow\n\n"
        "Support system:\n"
        "\u2022 Raise a ticket from the Support menu.\n"
        "\u2022 Pick the issue type, then describe it.\n"
        "\u2022 An admin will accept or reject it.\n"
        "\u2022 Once accepted, chat with the admin here.\n"
        "\u2022 When resolved, you'll be notified.\n\n"
        "Group commands (for admins):\n"
        "/report \u2014 report a message\n"
        "/ban, /unban, /del \u2014 moderation\n"
        "/adminlist, /pending, /stats \u2014 admin info\n"
        "/solved <ticket> \u2014 close a ticket"
    ),

    "channel_title": "\U0001F4E2 Our channel:",
    "channel_open": "Open Channel",
    "group_title": "\U0001F4AC Our group:",
    "group_open": "Open Group",

    "owner_title": "\U0001F6E1 Owner controls",
    "owner_manage_admins": "\U0001F464 Manage admins",
    "owner_captcha": "\U0001F916 Captcha",
    "owner_add_admin": "\u2795 Add admin",
    "owner_remove_admin": "\u2796 Remove admin",
    "owner_list_admins": "\U0001F4CB List admins",
    "owner_admin_added": "Admin added: {uid}",
    "owner_admin_removed": "Admin removed: {uid}",
    "owner_admin_list": "Admins:\n{list}",
    "owner_add_admin_prompt": "Send the user_id to add as admin.",
    "owner_remove_admin_prompt": "Send the user_id to remove from admins.",
    "owner_only": "Only owners can use this.",
    "admin_only": "Only admins can use this.",
    "invalid_id": "Invalid user id.",

    "captcha_title": "Captcha mode \u2014 current: {mode}",
    "captcha_off": "\u2B55 Off",
    "captcha_number": "\U0001F522 Number only",
    "captcha_number_ip": "\U0001F522 Number + IP",
    "captcha_set": "Captcha mode set to: {mode}",
    "mode_off": "off",
    "mode_number": "number only",
    "mode_number_ip": "number + IP",

    "captcha_prompt": "\U0001F510 Captcha required.\nSolve it here: {url}",
    "captcha_prompt_group": "\U0001F510 {name}, please solve the captcha to stay in the group.",
    "captcha_solved_ok": "\u2705 Verified.",
    "captcha_failed": "\u274C Captcha failed.",
    "captcha_wrong": "\u274C Wrong code. Try again.",
    "captcha_timeout": "\u23F0 Captcha timeout \u2014 removed.",
    "captcha_ip_duplicate": "\u274C This IP is already used by another account.",
    "captcha_kicked": "Removed: captcha not solved.",
"admin_ticket_header": "\U0001F3AB <b>New ticket</b> \u2014 {tid}",
    "admin_ticket_body": (
        "Type: {type}\n"
        "Name: {name}\n"
        "User ID: {uid}\n"
        "Username: {uname}\n"
        "Raised (IST): {time}\n\n"
        "Description:\n{desc}"
    ),
    "admin_accept": "\u2705 Accept",
    "admin_reject": "\u274C Reject",
    "admin_accepted": "Accepted by {admin}",
    "admin_rejected": "Rejected by {admin}",
    "admin_no_pending": "No pending tickets.",
    "pending_title": "Pending tickets:",
    "pending_row": "{tid} | {time} | click to open",
    "stats_title": "\U0001F4CA Ticket stats",
    "stats_body": (
        "Today: {today}\n"
        "Total: {total}\n"
        "Pending: {pending}\n"
        "Open: {open}\n"
        "Solved: {solved}\n"
        "Rejected: {rejected}"
    ),

    "user_ticket_accepted": "\u2705 Your ticket {tid} was accepted by an admin. You can now chat here \u2014 messages go to the admin.",
    "user_ticket_rejected": "\u274C Your ticket {tid} was rejected.",
    "user_ticket_solved": "\u2705 Ticket {tid} has been closed. Problem solved.",
    "user_ticket_solved_buttons_raise": "\U0001F4DD Raise another ticket",
    "user_ticket_solved_buttons_my": "\U0001F4C2 My tickets",

    "relay_to_admin_prefix": "\U0001F4AC <b>User reply</b> \u2014 {tid}",
    "relay_to_user_prefix": "\U0001F464 <b>Admin</b>:",

    "solved_usage": "Usage: /solved <ticket_id> or reply to the ticket message.",
    "solved_not_found": "Ticket not found.",
    "solved_done": "Ticket {tid} marked solved.",

    "report_usage": "Usage: /report (reply to a message) [reason] \u2014 or /report <user_id> [reason]",
    "report_received": "Report submitted to admins.",
    "report_header": "\U0001F6A8 <b>New report</b>",
    "report_reported_id": "Reported ID: {id}",
    "report_reported_uname": "Username: {uname}",
    "report_reported_name": "Name: {name}",
    "report_reason": "Reason: {reason}",
    "report_time": "Time (IST): {time}",
    "report_link": "Link: {link}",

    "adminlist_title": "\U0001F46E Admins",
    "adminlist_body": "Owners:\n{owners}\n\nAdmins:\n{admins}",

    "ban_usage": "Usage: /ban <user_id> (or reply to a message)",
    "ban_done": "Banned {uid}.",
    "unban_usage": "Usage: /unban <user_id> (or reply to a message)",
    "unban_done": "Unbanned {uid}.",
    "del_usage": "Reply to a message with /del.",
    "del_done": "Deleted.",

    "cancelled": "Cancelled.",
    "error_generic": "Something went wrong.",
}
