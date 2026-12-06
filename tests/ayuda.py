"""Ayuda común de las pruebas de API."""
import server


def entrar_oficina(client, usuario=None):
    """Abre la sesión de un funcionario y la deja puesta en el cliente: la bandeja (/api/casos y sus cambios)
    no responde sin ella. Sin `usuario`, entra la cuenta de Recoleta. Sirve en los dos modos del servidor:
    si hay clave definida (server.OFICINA['clave']) la manda; en modo demostración entra solo con el usuario."""
    datos = {'usuario': usuario or 'funcionario.recoleta'}
    if server.oficina_con_clave():
        datos['clave'] = server.OFICINA['clave']
    r = client.post('/api/oficina/sesion', json=datos)
    assert r.status_code == 200, r.text
    client.headers['Authorization'] = 'Bearer ' + r.json()['token']
    return r.json()
