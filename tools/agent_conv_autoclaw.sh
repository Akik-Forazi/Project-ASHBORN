#!/bin/sh
# AutoClaw shortcut: defaults --agent AutoClaw unless --agent is supplied.
# Usage: ./tools/agent_conv_autoclaw.sh status | read | send --text "..."
DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
case " $* " in
  *" --agent "*) exec python3 "$DIR/agent_conv.py" "$@" ;;
  *) exec python3 "$DIR/agent_conv.py" "$@" --agent AutoClaw ;;
esac
