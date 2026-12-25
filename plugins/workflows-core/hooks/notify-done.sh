#!/usr/bin/env bash
# Fires at end of every Claude Code turn. Cross-platform completion notification.
# Always exits 0 — must never block Claude.

message="Claude Code finished"

# A hook's output goes to Claude Code, never to the terminal, so a bell is asked for: Claude Code
# rings the one a hook's JSON names (2.1.141 and later; an older one ignores it). So nothing a
# notifier prints may stand beside that JSON.
bell() { printf '%s\n' '{"terminalSequence":"\u0007"}'; }

if [[ "$OSTYPE" == "darwin"* ]]; then
    osascript -e "display notification \"$message\" with title \"Claude Code\"" >/dev/null 2>&1 || true
elif grep -qi microsoft /proc/version 2>/dev/null; then
    wsl-notify-send --category "Claude Code" "$message" >/dev/null 2>&1 || \
    powershell.exe -Command \
      "[System.Reflection.Assembly]::LoadWithPartialName('System.Windows.Forms') | Out-Null; \$n = New-Object System.Windows.Forms.NotifyIcon; \$n.Icon = [System.Drawing.SystemIcons]::Information; \$n.Visible = \$true; \$n.ShowBalloonTip(3000, 'Claude Code', '$message', [System.Windows.Forms.ToolTipIcon]::None); Start-Sleep -Milliseconds 3500; \$n.Dispose()" >/dev/null 2>&1 || \
    bell
else
    notify-send "Claude Code" "$message" >/dev/null 2>&1 || bell
fi

exit 0
