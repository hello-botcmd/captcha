def register_all(app):
    from handlers.start import register as r_start
    from handlers.tickets import register as r_tickets
    from handlers.owner import register as r_owner
    from handlers.captcha import register as r_captcha
    from handlers.report import register as r_report
    from handlers.admin_cmds import register as r_cmds
    from handlers.relay import register as r_relay

    r_start(app)
    r_tickets(app)
    r_owner(app)
    r_captcha(app)
    r_report(app)
    r_cmds(app)
    r_relay(app)
