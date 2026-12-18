# Mulher — assets básicos v0.1 (2026-12-18)

Primeira unidade do mod **Humanos** (Kotlin, Mindustry), gerada do material
atual: modelo feminino rigado corrigido + poses agachada/sentada/pernas
cruzadas, escala oficial 1,75 m. Script reprodutível:
`../../tools/gerar_assets_mulher.py`. Originais intactos.

## Contrato do sprite

- Vista ortográfica cravada **90° de cima**; **frente para cima** do PNG.
- Pivô no **centro** do canvas; todas as camadas e poses compartilham
  origem e escala, então empilhar na ordem numerada reproduz o montado.
- Master **256 px = 1,40 m** de lado (caída: 2,10 m, corpo deitado).
  Sprite de jogo **96 px** em `../../assets/sprites/units/`; o corpo
  parado ocupa ~31 px dos 96 (≈1 tile no jogo).
- Direita da página = lado direito dela. (Renderizar +X para a direita
  espelharia a pessoa; o script corrige isso.)

## Camadas (ordem de desenho)

1. perna-esquerda · 2. perna-direita · 3. pé-esquerdo · 4. pé-direito ·
5. tronco-inferior · 6. tronco-superior · 7. braço-esquerdo ·
8. braço-direito · 9. cabeça (cabelo comprido + coque atrás, crescente
do rosto na frente) · 10. máscara-equipe (branca, tingir com a cor do time)

Cada camada é a projeção cheia daquela parte do corpo (separação pela
junta dominante do skinning), para girar separada sem abrir buraco:
**base** = camadas 1–5 segue o deslocamento; **cima** = 6–9 segue a mira.

## Poses

parada (antebraços à frente-lateral; braço colado some sob o cabelo no
90° literal) · andando-a / andando-b (fases opostas do Walk, espelhar/
alternar fecha o ciclo) · braços-frente (construir/minerar) · carregando ·
mirando · agachada · sentada · pernas-cruzadas · caída (deitada de costas,
cabeça para a frente). Acessórios placeholder alinhados às mãos: caixa,
ferramenta, arma-curta. Sombra separada em `256/sombra.png`.

## Cor

Placeholder de leitura de jogo, **não é a cor definitiva**: camiseta verde
(da referência original da mulher), calça escura, cabelo castanho, pele
salmão. A pasta `256-neutro/` tem as mesmas camadas sem cor, como o
material atual. Cor definitiva entra depois, sem refazer geometria.

## Limites honestos

- O cabelo comprido do modelo cobre boa parte do tronco na vista de cima;
  a camada tronco-superior isolada é pequena porque o tronco do modelo é
  estreito (0,26 m) perto do cabelo (0,40 m). É o material atual, medido.
- Ferramenta e arma são silhuetas placeholder; a arma-curta já atira no
  código (trabalhadora e combatente trocando o acessório pela ação).
- Agachada/sentada/cruzadas/caída são assets prontos, mas o código Kotlin
  v0.1 ainda não as usa em jogo (entram com estados próprios depois).
- Não testado no celular; compilação e teste no jogo são o próximo passo.
