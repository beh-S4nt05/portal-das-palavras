from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
SPEC=yaml.safe_load((ROOT/'contracts/openapi.yaml').read_text('utf-8'))
DTO=(ROOT/'android/data/src/main/kotlin/br/com/portaldaspalavras/data/remote/PortalApi.kt').read_text('utf-8')
ROTAS={
    '/v1/wallet':'get', '/v1/wallet/transactions':'get', '/v1/daily/refresh':'post',
    '/v1/generations/extra':'post','/v1/generations/{generation_id}':'get',
    '/v1/purchases/packages':'get','/v1/purchases/verify':'post',
    '/v1/purchases/checkout':'post'
}

def test_rotas_e_verbos_em_ambos_os_lados():
    assert {k:v for k,v in ROTAS.items()} == {p:next(iter(operations)) for p,operations in SPEC['paths'].items()}
    for route, method in ROTAS.items():
        assert route.removeprefix('/') in DTO
        assert f'@{method.upper()}' in DTO

def test_controle_de_creditos_e_idempotencia():
    assert SPEC['components']['schemas']['DailyInspiration']['properties']['cost_credits']['const'] == 0
    assert SPEC['components']['schemas']['WalletResponse']['properties']['balance']['minimum'] == 0
    for route in ('/v1/generations/extra','/v1/purchases/verify'):
        item=SPEC['paths'][route]['post']
        assert any(p.get('name') == 'Idempotency-Key' and p.get('required') for p in item['parameters'])

def test_respostas_padronizadas_e_pt_br():
    schema=SPEC['components']['schemas']['ApiError']
    assert {'code','message','request_id'} <= set(schema['required'])
    assert 'INSUFFICIENT_CREDITS' in schema['properties']['code']['enum']
