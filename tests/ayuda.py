"""Ayuda común de las pruebas de API."""
import server


def entrar_oficina(client):
    """Abre la sesión del funcionario de demostración y la deja puesta en el cliente: la bandeja
    (/api/casos y sus cambios) no responde sin ella."""
    r = client.post('/api/oficina/sesion', json={'usuario': server.OFICINA['usuario'], 'clave': server.OFICINA['clave']})
    assert r.status_code == 200, r.text
    client.headers['Authorization'] = 'Bearer ' + r.json()['token']
    return r.json()
