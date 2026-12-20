#!/bin/sh
# Installa il controllo di esportazione come hook pre-push di git:
# ogni «git push» parte solo se il controllo è superato.
set -e
radice=$(git rev-parse --show-toplevel)
hook="$radice/.git/hooks/pre-push"
cat > "$hook" <<'HOOK'
#!/bin/sh
radice=$(git rev-parse --show-toplevel)
python3 "$radice/strumenti/controllo-esportazione.py" "$radice" --rigoroso || {
  echo "Push fermato dal controllo di esportazione: correggi e riprova." >&2
  exit 1
}
HOOK
chmod +x "$hook"
echo "Controllo di esportazione installato in $hook"
