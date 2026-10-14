from odoo import _, fields, models
from odoo.exceptions import UserError


class FetchmailServer(models.Model):
    _inherit = 'fetchmail.server'

    carpeta_imap = fields.Char(
        string='Carpeta IMAP',
        default='INBOX',
        help='Carpeta de la casilla que Odoo revisa. Por defecto INBOX (comportamiento '
             'estándar de Odoo). Ej. "Odoo" si una regla del proveedor de correo mueve '
             'ahí las respuestas al catchall y los rebotes.')

    def _carpeta_imap_para_select(self):
        """Nombre de la carpeta listo para el comando SELECT, o None si es INBOX
        (en ese caso no se toca nada y Odoo se comporta como siempre)."""
        self.ensure_one()
        carpeta = (self.carpeta_imap or '').strip()
        if not carpeta or carpeta.upper() == 'INBOX':
            return None
        # imaplib no agrega comillas por su cuenta: sin ellas, una carpeta con
        # espacios rompe el comando.
        return '"%s"' % carpeta.replace('\\', '\\\\').replace('"', '\\"')

    def connect(self, allow_archived=False):
        connection = super().connect(allow_archived=allow_archived)
        carpeta = self._carpeta_imap_para_select() if self._get_connection_type() == 'imap' else None
        if carpeta:
            # fetch_mail() de Odoo llama a select() sin argumentos (= INBOX) y no
            # tiene ningún punto de extensión para la carpeta -- se reemplaza
            # select() de esta conexión para que su valor por defecto sea la
            # carpeta configurada, sin reescribir fetch_mail() entero.
            select_original = connection.select
            connection.select = lambda mailbox=carpeta, readonly=False: select_original(mailbox, readonly)
        return connection

    def button_confirm_login(self):
        res = super().button_confirm_login()
        # "Probar y confirmar" solo prueba el login: además se verifica que la
        # carpeta exista, si no el servidor quedaría confirmado y cada revisión
        # fallaría en silencio (solo en el log).
        for server in self:
            if not server._carpeta_imap_para_select() or server._get_connection_type() != 'imap':
                continue
            connection = server.connect(allow_archived=True)
            try:
                estado, _datos = connection.select()
                if estado != 'OK':
                    _estado, carpetas = connection.list()
                    nombres = '\n'.join(c.decode(errors='replace') for c in carpetas or [] if c)
                    raise UserError(_(
                        'La carpeta "%(carpeta)s" no existe en esta casilla. Carpetas disponibles:\n%(nombres)s',
                        carpeta=server.carpeta_imap, nombres=nombres))
                connection.close()
            finally:
                try:
                    connection.logout()
                except Exception:
                    pass
        return res
