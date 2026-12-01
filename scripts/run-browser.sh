#!/bin/sh
# Ejecuta un script de Playwright. En el VPS (sin sudo) Chromium necesita librerías del entorno
# micromamba «browserlibs»; en otro PC basta con `npx playwright install chromium` una vez.
LIBS="$HOME/.local/micromamba/envs/browserlibs/lib"
[ -d "$LIBS" ] && export LD_LIBRARY_PATH="$LIBS${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
exec node "$@"
