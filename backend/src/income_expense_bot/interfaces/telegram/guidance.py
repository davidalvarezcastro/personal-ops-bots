START_REPLY = (
    "This bot is ready. Send /help for the list of commands and their syntax."
)

HELP_REPLY = """\
Commands:

/start
  Welcome and confirm the bot is ready.

/help
  Show this command list.

/expense <amount> [<currency>] [<category>] <merchant...> [-- <notes...>]
  Record an expense. Currency is optional (EUR default). Yen: JPY or JP¥. Yuan: ¥, RMB, CNY, CN¥.
  Optional notes after --. Example: /expense 12,50 € Mercadona

/income <amount> [<currency>] [<category>] <source...> [-- <notes...>]
  Record income. Currency is optional (EUR default). Example: /income 1800 Salary Company

/balance [<start_date>] [<end_date>]
  Show net and totals by category. Dates are YYYY-MM-DD.
  No dates: current calendar month (Europe/Madrid).

/recurring
  List recurring rules (created and next due).

/recurring add <expense|income> <amount> [<currency>] [<category>] <payee...> <day> [-- <notes...>]
  Create a monthly rule. Day is 1-28.

/recurring edit <id> <amount> [<currency>] [<category>] <payee...> <day> [-- <notes...>]
/recurring on <id>
/recurring off <id>
/recurring del <id>
"""
