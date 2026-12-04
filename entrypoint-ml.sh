#!/bin/bash
# Envuelve el /entrypoint.sh oficial de la imagen de Odoo para fijar la
# contraseña maestra (admin_passwd) desde la variable ODOO_ADMIN_PASSWD.
#
# La contraseña no puede ir en odoo.conf porque este repo es público. Sin
# admin_passwd, Odoo usa "admin" por defecto, y esa contraseña protege los
# respaldos y el borrado de bases por RPC aunque list_db = False desactive el
# administrador web. Si la variable no está, se genera una aleatoria en cada
# arranque: nadie la conoce, así que esas operaciones quedan inutilizables.

set -e

ODOO_RC="${ODOO_RC:-/etc/odoo/odoo.conf}"

if [ -z "$ODOO_ADMIN_PASSWD" ]; then
    echo "AVISO: ODOO_ADMIN_PASSWD no está definida; se usa una contraseña maestra aleatoria." >&2
    ODOO_ADMIN_PASSWD="$(head -c 32 /dev/urandom | base64)"
fi

# Se reescribe el archivo en el lugar (no con mv): el usuario odoo es dueño
# del archivo, no necesariamente de /etc/odoo.
conf="$(grep -v -E '^\s*admin_passwd\s*=' "$ODOO_RC")"
printf '%s\nadmin_passwd = %s\n' "$conf" "$ODOO_ADMIN_PASSWD" > "$ODOO_RC"

exec /entrypoint.sh "$@"
