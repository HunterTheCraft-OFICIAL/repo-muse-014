#!/usr/bin/env python3
"""Assets básicos da Mulher (Humanos 90° Mindustry) a partir do material atual.

Fonte: rig corrigido feminino + poses agachada/sentada/cruzadas (Hunyuan,
escala oficial 1,75 m). Render ortográfico cravado 90° de cima, frente (+Z)
para cima do sprite, pivô no centro do canvas. Canvas master 256 px =
1,40 m de lado (caída: 2,10 m). Camadas separadas por junta dominante do
skinning; empilhar as camadas na ordem numerada reproduz o montado.
Cor é placeholder de leitura de jogo (verde da referência original);
a versão neutra preserva o material sem cor.
"""
import copy, json, math, os, sys, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.expanduser('~/workspace/mindustry-humanos')
MANEQUINS = os.path.expanduser(
    '~/workspace/projects/manequins-3d/hunyuan3d-2026-12-17')
sys.path.insert(0, os.path.join(MANEQUINS, 'poses-feminina'))
from gerar_poses import load_glb, acc_view, apply_world_rot, parent_map, globals_
from conferir_poses import skinned, sample_anim

SCALE = 0.8802301851860124
SHIFT = np.array([0.03173, 0.0, 0.00609])
MASTER = 256
SS = 3                      # supersampling do render
EXTENT = 1.40               # metros por lado do canvas (poses em pé)
OUT = os.path.join(ROOT, 'assets-src', 'mulher-v0.1')
SPRITES = os.path.join(ROOT, 'assets', 'sprites', 'units')

LAYERS = ['perna-esquerda', 'perna-direita', 'pe-esquerdo', 'pe-direito',
          'tronco-inferior', 'tronco-superior',
          'braco-esquerdo', 'braco-direito', 'cabeca']
ORDER = {name: i + 1 for i, name in enumerate(LAYERS)}

PALETTE = {  # placeholder de leitura; cor definitiva depois
    'pele': (232, 160, 122), 'cabelo': (74, 47, 35),
    'camiseta': (63, 158, 77), 'calca': (55, 65, 81),
    'sapato': (34, 37, 42),
}
NEUTRAL = {k: (186, 186, 186) for k in PALETTE}
NEUTRAL.update({'cabelo': (120, 120, 120), 'sapato': (90, 90, 90),
                'calca': (150, 150, 150)})
OUTLINE = (28, 30, 34, 255)


def layer_category(joint):
    j = joint.lower()
    if 'head' in j or 'neck' in j:
        return 'cabeca', 'cabelo'
    if 'upperarm_l' in j or 'clavicle_l' in j and False:
        return 'braco-esquerdo', 'camiseta'
    if 'upperarm_r' in j:
        return 'braco-direito', 'camiseta'
    if any(s in j for s in ('lowerarm_l', 'hand_l', '_l')) and \
            any(s in j for s in ('lowerarm', 'hand', 'index', 'middle',
                                 'pinky', 'ring', 'thumb')):
        return 'braco-esquerdo', 'pele'
    if any(s in j for s in ('lowerarm', 'hand', 'index', 'middle',
                            'pinky', 'ring', 'thumb')):
        return 'braco-direito', 'pele'
    if 'thigh_l' in j or 'calf_l' in j:
        return 'perna-esquerda', 'calca'
    if 'thigh_r' in j or 'calf_r' in j:
        return 'perna-direita', 'calca'
    if 'foot_l' in j or 'ball_l' in j:
        return 'pe-esquerdo', 'sapato'
    if 'foot_r' in j or 'ball_r' in j:
        return 'pe-direito', 'sapato'
    if 'pelvis' in j or 'root' in j:
        return 'tronco-inferior', 'calca'
    return 'tronco-superior', 'camiseta'   # spine_*, clavicle_*


class Model:
    def __init__(self, path, already_scaled):
        self.g, self.buf = load_glb(path)
        self.already_scaled = already_scaled
        prim = self.g['meshes'][0]['primitives'][0]
        joints = self.g['skins'][0]['joints']
        names = [self.g['nodes'][j].get('name', '') for j in joints]
        J = acc_view(self.g, self.buf, prim['attributes']['JOINTS_0']).astype(int)
        W = acc_view(self.g, self.buf, prim['attributes']['WEIGHTS_0']).astype(float)
        dom = J[np.arange(len(J)), np.argmax(W, axis=1)]
        lc = [layer_category(names[d]) for d in dom]
        self.vert_layer = np.array([x[0] for x in lc])
        self.vert_cat = np.array([x[1] for x in lc])
        self.idx = acc_view(self.g, self.buf, prim['indices']).reshape(-1, 3).astype(int)
        # camada/categoria do triângulo = maioria dos vértices
        self.tri_layer = []
        self.tri_cat = []
        for tri in self.idx:
            ls = [self.vert_layer[v] for v in tri]
            cs = [self.vert_cat[v] for v in tri]
            self.tri_layer.append(max(set(ls), key=ls.count))
            self.tri_cat.append(max(set(cs), key=cs.count))
        self.tri_layer = np.array(self.tri_layer)
        self.tri_cat = np.array(self.tri_cat)

    def pose(self, nodes=None):
        P, idx, _ = skinned(self.g, self.buf, nodes)
        if not self.already_scaled:
            P = (P + SHIFT) * SCALE
        return P

    def joint_world(self, nodes, name):
        ni = {n['name']: i for i, n in enumerate(nodes) if 'name' in n}
        G = globals_(nodes)
        p = G[ni[name]][:3, 3].copy()
        if not self.already_scaled:
            p = (p + SHIFT) * SCALE
        return p

    def custom_nodes(self, rots):
        nodes = copy.deepcopy(self.g['nodes'])
        ni = {n['name']: i for i, n in enumerate(nodes) if 'name' in n}
        pm = parent_map(nodes)
        for name, axis, deg in rots:
            apply_world_rot(nodes, ni, pm, name, axis, deg)
        return nodes

    def anim_nodes(self, anim_name, t):
        anim = [a for a in self.g['animations'] if a['name'] == anim_name][0]
        return sample_anim(self.g, self.buf, anim, t)


def render_layers(model, P, head_pos, extent=EXTENT, bun=True):
    """Retorna dict camada -> (colorido, neutro) RGBA MASTER, frente p/ cima."""
    size = MASTER * SS
    tri = model.idx
    T = P[tri]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    nl = np.linalg.norm(n, axis=1); nl[nl == 0] = 1
    n = n / nl[:, None]
    light = np.array([0.35, 0.85, 0.45]); light /= np.linalg.norm(light)
    shade = 0.70 + 0.42 * np.maximum(n @ light, 0)
    # projeção 90°: x -> direita, z (frente) -> cima da imagem
    # direita da pagina = -X do modelo; +X p/ direita espelharia a pessoa
    XY = np.stack([(-P[:, 0] / extent + 0.5) * size,
                   (0.5 - P[:, 2] / extent) * size], axis=1)
    depth = T[:, :, 1].mean(axis=1)
    vis = n[:, 1] > 0.04
    result = {}
    for layer in LAYERS:
        all_sel = np.where(model.tri_layer == layer)[0]
        all_sel = all_sel[np.argsort(depth[all_sel])]
        sel = np.where(vis & (model.tri_layer == layer))[0]
        sel = sel[np.argsort(depth[sel])]
        imgs = []
        for palette in (PALETTE, NEUTRAL):
            img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
            dr = ImageDraw.Draw(img)
            if layer == 'cabeca' and bun and head_pos is not None:
                # coque atrás da cabeça (referência original: mulher de coque)
                cx = (-head_pos[0] / extent + 0.5) * size
                cy = (0.5 - (head_pos[2] - 0.105) / extent) * size
                r = 0.058 / extent * size
                c = tuple(int(v * 0.82) for v in palette['cabelo']) + (255,)
                dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
            for k in all_sel:  # projecao cheia: camada solida ao girar separada
                base = palette[model.tri_cat[k]]
                col = tuple(min(255, int(v * shade[k] * 0.80))
                            for v in base) + (255,)
                dr.polygon([tuple(XY[v]) for v in tri[k]], fill=col)
            for k in sel:
                cat = model.tri_cat[k]
                if layer == 'cabeca' and head_pos is not None and \
                        T[k, :, 2].mean() > head_pos[2] + 0.055:
                    cat = 'pele'  # crescente do rosto na frente da cabeca
                base = palette[cat]
                col = tuple(min(255, int(v * shade[k])) for v in base) + (255,)
                dr.polygon([tuple(XY[v]) for v in tri[k]], fill=col)
            imgs.append(img)
        # contorno: dilata o alfa e pinta atrás (mesmo nos dois)
        alpha = imgs[0].split()[3]
        dil = alpha.filter(ImageFilter.MaxFilter(2 * SS + 1))
        outlined = []
        for img in imgs:
            back = Image.new('RGBA', (size, size), OUTLINE)
            back.putalpha(dil)
            back.alpha_composite(img)
            outlined.append(back.resize((MASTER, MASTER), Image.LANCZOS))
        result[layer] = tuple(outlined)
    return result


def team_mask(layers):
    """Máscara branca (ombros + faixa das costas) p/ cor de equipe/cell."""
    size = MASTER
    clip = Image.new('L', (size, size), 0)
    for name in ('tronco-superior', 'braco-esquerdo', 'braco-direito'):
        a = layers[name][0].split()[3]
        clip = Image.fromarray(np.maximum(np.array(clip), np.array(a)))
    shape = Image.new('L', (size, size), 0)
    dr = ImageDraw.Draw(shape)
    def px(x, z):
        return ((x / EXTENT + 0.5) * size, (0.5 - z / EXTENT) * size)
    for sx in (-0.175, 0.175):                      # ombreiras
        cx, cy = px(sx, 0.01)
        rx, ry = 0.085 / EXTENT * size, 0.075 / EXTENT * size
        dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    x0, y0 = px(-0.20, -0.065); x1, y1 = px(0.20, -0.145)   # faixa das costas
    dr.rectangle([x0, y0, x1, y1], fill=255)
    mask = Image.fromarray(np.minimum(np.array(shape), np.array(clip)))
    out = Image.new('RGBA', (size, size), (255, 255, 255, 255))
    out.putalpha(mask)
    return out


def shadow(extent=EXTENT, rx=0.26, rz=0.21):
    img = Image.new('RGBA', (MASTER, MASTER), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    cx = cy = MASTER / 2
    dr.ellipse([cx - rx / extent * MASTER, cy - rz / extent * MASTER,
                cx + rx / extent * MASTER, cy + rz / extent * MASTER],
               fill=(0, 0, 0, 70))
    return img.filter(ImageFilter.GaussianBlur(6))


def stack(layers, which=0, names=LAYERS, with_shadow=False):
    img = Image.new('RGBA', (MASTER, MASTER), (0, 0, 0, 0))
    if with_shadow:
        img.alpha_composite(shadow())
    for name in names:
        img.alpha_composite(layers[name][which])
    return img


def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)


POSES_ROTS = {
    # parada 'aberta': antebraços p/ frente-lateral, senão o cabelo
    # comprido do modelo esconde os braços no 90° literal
    'parada': [('upperarm_l', 'z', -12), ('upperarm_r', 'z', 12),
               ('upperarm_l', 'x', -10), ('upperarm_r', 'x', -10),
               ('lowerarm_l', 'x', -14), ('lowerarm_r', 'x', -14)],
    'mirando': [('upperarm_l', 'z', -14), ('upperarm_r', 'z', 14),
                ('upperarm_l', 'x', -70), ('upperarm_r', 'x', -70),
                ('lowerarm_l', 'x', -14), ('lowerarm_r', 'x', -14),
                ('lowerarm_l', 'z', -16), ('lowerarm_r', 'z', 16)],
    'bracos-frente': [('upperarm_l', 'z', -16), ('upperarm_r', 'z', 16),
                      ('upperarm_l', 'x', -72), ('upperarm_r', 'x', -72),
                      ('lowerarm_l', 'x', -10), ('lowerarm_r', 'x', -10),
                      ('lowerarm_l', 'z', 10), ('lowerarm_r', 'z', -10)],
    'carregando': [('upperarm_l', 'z', -20), ('upperarm_r', 'z', 20),
                   ('upperarm_l', 'x', -48), ('upperarm_r', 'x', -48),
                   ('lowerarm_l', 'x', -62), ('lowerarm_r', 'x', -62),
                   ('lowerarm_l', 'z', 14), ('lowerarm_r', 'z', -14)],
}


def accessories():
    """Acessórios placeholder alinhados às mãos (frente p/ cima, mesmo pivô)."""
    def canvas():
        return Image.new('RGBA', (MASTER, MASTER), (0, 0, 0, 0))
    def px(x, z):
        return ((x / EXTENT + 0.5) * MASTER, (0.5 - z / EXTENT) * MASTER)
    def m(v):
        return v / EXTENT * MASTER
    out = {}
    # caixa carregada à frente do peito
    img = canvas(); dr = ImageDraw.Draw(img)
    x0, y0 = px(-0.18, 0.52); x1, y1 = px(0.18, 0.20)
    dr.rounded_rectangle([x0, y0, x1, y1], radius=8,
                         fill=(166, 116, 66, 255), outline=OUTLINE, width=4)
    cx, cy = px(0, 0.36)
    dr.line([cx, y0, cx, y1], fill=(120, 82, 44, 255), width=7)
    dr.line([x0, cy, x1, cy], fill=(120, 82, 44, 255), width=7)
    out['caixa'] = img
    # ferramenta (chave) na mão direita, apontando p/ frente
    img = canvas(); dr = ImageDraw.Draw(img)
    hx, hy = px(0.13, 0.40); tx, ty = px(0.20, 0.66)
    dr.line([hx, hy, tx, ty], fill=(150, 156, 164, 255), width=13)
    dr.line([hx, hy, tx, ty], fill=(196, 202, 210, 255), width=7)
    r = m(0.045)
    dr.ellipse([tx - r, ty - r, tx + r, ty + r],
               fill=(196, 202, 210, 255), outline=OUTLINE, width=3)
    cut = Image.new('L', (MASTER, MASTER), 0)
    ImageDraw.Draw(cut).polygon(
        [(tx, ty - r), (tx + r * 1.2, ty - r * 1.5), (tx + r * 0.3, ty)],
        fill=255)
    arr = np.array(img); arr[np.array(cut) > 0] = 0
    img = Image.fromarray(arr)
    out['ferramenta'] = img
    # arma curta segurada com as duas mãos, cano p/ frente
    img = canvas(); dr = ImageDraw.Draw(img)
    x0, y0 = px(-0.035, 0.68); x1, y1 = px(0.035, 0.34)
    dr.rounded_rectangle([x0, y0, x1, y1], radius=5,
                         fill=(52, 56, 62, 255), outline=OUTLINE, width=3)
    x0, y0 = px(-0.07, 0.46); x1, y1 = px(0.07, 0.36)
    dr.rounded_rectangle([x0, y0, x1, y1], radius=5,
                         fill=(96, 66, 40, 255), outline=OUTLINE, width=3)
    out['arma-curta'] = img
    return out


def main():
    rig = Model(os.path.join(MANEQUINS, 'rig-corrigido',
                             'manequim-feminino-rig-corrigido.glb'), False)
    poses = {}
    for name, rots in POSES_ROTS.items():
        nodes = rig.custom_nodes(rots)
        poses[name] = (rig, rig.pose(nodes), rig.joint_world(nodes, 'head'), EXTENT, True)
    for name, t in (('andando-a', 0.4), ('andando-b', 1.2)):
        nodes = rig.anim_nodes('Walk', t)
        poses[name] = (rig, rig.pose(nodes), rig.joint_world(nodes, 'head'), EXTENT, True)
    for name in ('agachada', 'sentada', 'pernas-cruzadas'):
        model = Model(os.path.join(MANEQUINS, 'poses-feminina',
                                   f'feminino-{name}.glb'), True)
        nodes = model.g['nodes']
        poses[name] = (model, model.pose(), model.joint_world(nodes, 'head'),
                       EXTENT, True)
    # caída: corpo deitado de costas, cabeça p/ frente (+Z), pés p/ trás
    nodes = rig.custom_nodes(POSES_ROTS['parada'])
    P = rig.pose(nodes).copy()
    fallen = np.stack([P[:, 0], P[:, 2] + 0.16, P[:, 1] - 0.875], axis=1)
    poses['caida'] = (rig, fallen, None, 2.10, False)

    report = {}
    rendered = {}
    for name, (model, P, head, extent, bun) in poses.items():
        layers = render_layers(model, P, head, extent, bun)
        rendered[name] = layers
        for layer in LAYERS:
            save(layers[layer][0],
                 f'{OUT}/256/{name}/{ORDER[layer]:02d}-{layer}.png')
            save(layers[layer][1],
                 f'{OUT}/256-neutro/{name}/{ORDER[layer]:02d}-{layer}.png')
        save(stack(layers, 0, with_shadow=True), f'{OUT}/256/{name}/montado.png')
        save(stack(layers, 1, with_shadow=True),
             f'{OUT}/256-neutro/{name}/montado.png')
        save(team_mask(layers), f'{OUT}/256/{name}/10-mascara-equipe.png')
        report[name] = {
            'extent_m': extent,
            'largura_x_m': round(float(P[:, 0].max() - P[:, 0].min()), 3),
            'profundidade_z_m': round(float(P[:, 2].max() - P[:, 2].min()), 3),
            'altura_y_m': round(float(P[:, 1].max() - P[:, 1].min()), 3),
        }
        print(name, report[name])

    save(shadow(), f'{OUT}/256/sombra.png')
    acc = accessories()
    for name, img in acc.items():
        save(img, f'{OUT}/256/acessorio-{name}.png')

    # ---- sprites de jogo (96 px) p/ o mod Kotlin ----
    def game(img, filename, size=96):
        save(img.resize((size, size), Image.LANCZOS),
             os.path.join(SPRITES, filename))
    idle = rendered['parada']
    game(stack(idle, 0), 'mulher.png')
    game(team_mask(idle), 'mulher-cell.png')
    base = ['perna-esquerda', 'perna-direita', 'pe-esquerdo', 'pe-direito',
            'tronco-inferior']
    cima = ['tronco-superior', 'braco-esquerdo', 'braco-direito', 'cabeca']
    for pose in ('parada', 'andando-a', 'andando-b'):
        game(stack(rendered[pose], 0, base), f'mulher-base-{pose}.png')
    for pose in ('parada', 'bracos-frente', 'carregando', 'mirando'):
        game(stack(rendered[pose], 0, cima), f'mulher-cima-{pose}.png')
        game(team_mask(rendered[pose]), f'mulher-cell-{pose}.png')
    for pose in ('agachada', 'sentada', 'pernas-cruzadas', 'caida'):
        game(stack(rendered[pose], 0), f'mulher-{pose}.png')
    for name, img in acc.items():
        game(img, f'mulher-{name}.png')
    game(stack(idle, 0), 'mulher-icone.png', 64)

    # ---- folha de conferência + GIF andando ----
    sheet = make_sheet(rendered, acc)
    save(sheet, f'{OUT}/folha-conferencia-mulher-v0.1.png')
    frames = []
    for pose in ('andando-a', 'parada', 'andando-b', 'parada'):
        f = Image.new('RGBA', (MASTER, MASTER), (58, 62, 58, 255))
        f.alpha_composite(stack(rendered[pose], 0, with_shadow=True))
        frames.append(f.convert('RGB').resize((192, 192), Image.LANCZOS))
    frames[0].save(f'{OUT}/andando-a-b.gif', save_all=True,
                   append_images=frames[1:], duration=220, loop=0)
    json.dump(report, open(f'{OUT}/relatorio.json', 'w'), indent=2,
              ensure_ascii=False)
    with zipfile.ZipFile(f'{OUT}/mulher-v0.1.zip', 'w',
                         zipfile.ZIP_DEFLATED) as z:
        for base_dir, _, files in os.walk(OUT):
            for fn in files:
                if fn.endswith('.zip'):
                    continue
                p = os.path.join(base_dir, fn)
                z.write(p, os.path.relpath(p, os.path.dirname(OUT)))
    print('OK', OUT)


def make_sheet(rendered, acc):
    cell, label_h, cols = 300, 34, 4
    items = []
    for pose in ('parada', 'andando-a', 'andando-b', 'bracos-frente',
                 'carregando', 'mirando', 'agachada', 'sentada', 'pernas-cruzadas',
                 'caida'):
        items.append((pose, stack(rendered[pose], 0, with_shadow=True)))
    # carregando + caixa, bracos-frente + ferramenta/arma
    for label, pose, a in (('carregando+caixa', 'carregando', 'caixa'),
                           ('frente+ferramenta', 'bracos-frente', 'ferramenta'),
                           ('mirando+arma', 'mirando', 'arma-curta')):
        img = stack(rendered[pose], 0, with_shadow=True)
        img.alpha_composite(acc[a])
        items.append((label, img))
    rows = math.ceil(len(items) / cols) + 2
    sheet = Image.new('RGB', (cols * cell, rows * (cell + label_h) + 60),
                      (245, 243, 238))
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(
            '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)
        small = ImageFont.truetype(
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 19)
    except Exception:
        font = small = ImageFont.load_default()
    dr.text((16, 14), 'Mulher — assets básicos v0.1 · 90° de cima · frente p/ cima',
            fill=(30, 30, 30), font=font)
    for i, (label, img) in enumerate(items):
        x = (i % cols) * cell; y = 60 + (i // cols) * (cell + label_h)
        dr.rectangle([x + 6, y + label_h, x + cell - 6, y + label_h + cell - 12],
                     fill=(74, 80, 74))
        for g in range(1, 4):
            gx = x + 6 + g * (cell - 12) / 4
            dr.line([gx, y + label_h, gx, y + label_h + cell - 12],
                    fill=(88, 94, 88))
            gy = y + label_h + g * (cell - 12) / 4
            dr.line([x + 6, gy, x + cell - 6, gy], fill=(88, 94, 88))
        sheet.paste(img.resize((cell - 12, cell - 12), Image.LANCZOS),
                    (x + 6, y + label_h), img.resize((cell - 12, cell - 12),
                                                     Image.LANCZOS))
        dr.text((x + 10, y + 4), label, fill=(30, 30, 30), font=small)
    # camadas explodidas da parada + tamanhos de jogo
    y = 60 + math.ceil(len(items) / cols) * (cell + label_h)
    dr.text((16, y + 4), 'Camadas (parada) na ordem de desenho:',
            fill=(30, 30, 30), font=small)
    idle = rendered['parada']
    names = LAYERS + ['mascara']
    w = cols * cell // len(names)
    for i, name in enumerate(names):
        img = team_mask(idle) if name == 'mascara' else idle[name][0]
        bg = Image.new('RGBA', (MASTER, MASTER), (74, 80, 74, 255))
        bg.alpha_composite(img)
        sheet.paste(bg.resize((w - 8, w - 8), Image.LANCZOS),
                    (i * w + 4, y + label_h))
        dr.text((i * w + 6, y + label_h + w - 2),
                name.replace('-', '-\n'), fill=(30, 30, 30), font=small)
    y2 = y + label_h + w + 70
    dr.text((16, y2), 'Leitura em tamanho de jogo (96 / 64 / 48 / 32 px):',
            fill=(30, 30, 30), font=small)
    x = 16
    for s in (96, 64, 48, 32):
        img = stack(idle, 0, with_shadow=True).resize((s, s), Image.LANCZOS)
        bg = Image.new('RGBA', (s, s), (74, 80, 74, 255)); bg.alpha_composite(img)
        sheet.paste(bg.convert('RGB'), (x, y2 + 30)); x += s + 40
    return sheet


if __name__ == '__main__':
    main()
