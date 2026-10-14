{
    'name': 'Carpeta IMAP en correo entrante',
    'version': '18.0.1.0.0',
    'category': 'Productivity/Discuss',
    'summary': 'Permite que un servidor de correo entrante lea una carpeta IMAP distinta de INBOX',
    'description': """
        Odoo 18 estándar solo lee la bandeja INBOX de cada servidor IMAP.
        Este módulo agrega el campo "Carpeta IMAP" al servidor de correo
        entrante, para que Odoo lea solo una carpeta (ej. "Odoo") a la que una
        regla del proveedor de correo mueve las respuestas al catchall y los
        rebotes. Así Odoo y las personas pueden compartir una misma casilla sin
        pisarse: Odoo solo toma correos no leídos, y una persona que abre un
        correo en el INBOX antes de que Odoo lo procese hacía que Odoo lo
        saltara para siempre.
    """,
    'author': 'Mueblería Latina DyF SPA',
    'depends': [
        'mail',
    ],
    'data': [
        'views/fetchmail_server_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
