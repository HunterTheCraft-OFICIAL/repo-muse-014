# Mindustry — Humanos

Mod que adiciona a unidade **Humano** ao Mindustry: vista top-down 90° literal,
montada por partes articuladas (cabeça, tronco superior, tronco inferior, pés,
braços, mãos e acessórios), variantes masculina e feminina com os mesmos pivôs.

Estado em 2026-12-18: **mod em Kotlin** (decisão do Augusto), estrutura do
template oficial do Anuken (Mindustry v160.3), primeira unidade **Mulher**
com assets básicos em camadas gerados do modelo feminino rigado atual
(escala 1,75 m). Repositório local privado, sem remote até o Augusto decidir.

- `src/humanos/` — código Kotlin: `HumanosMod`, `HumanosContent`,
  `MulherUnitType` (base gira com o deslocamento e alterna
  andando-a/b; cima gira com a mira e muda de pose por estado;
  máscara de equipe tingida com a cor do time).
- `assets/sprites/units/` — sprites de jogo 96 px da Mulher.
- `assets-src/mulher-v0.1/` — master 256 px, camadas separadas por pose,
  versão neutra sem cor, folha de conferência, GIF andando e zip.
- `tools/gerar_assets_mulher.py` — gera tudo de novo do material atual.
- `poses-realistas/` — folhas de referência aprovadas, sem alteração.

Build: JDK 17 + `./gradlew jar` gera o jar de desktop em `build/libs/`;
`./gradlew deploy` (com SDK Android) gera o jar combinado desktop+Android.
Em 2026-12-18 o `build/libs/humanos.jar` combinado foi gerado com d8
(min-api 21, `classes.dex` com as classes do mod e a stdlib do Kotlin,
21 sprites, `java: true` no `mod.hjson`), ainda sem teste dentro do jogo.
Em 2026-12-18 o código **compilou** contra o `dependencies.jar` oficial
v160.3 (kotlinc 2.3.20, alvo JVM 1.8) e o jar de desktop foi empacotado;
o daemon do Gradle não subiu nesta máquina, então a compilação foi manual
equivalente à task `jar`. Ainda não testado dentro do jogo nem no celular.

## Placar das poses (veredito do Augusto, 2026-12-12)

- **Folha 1 — Locomoção: as 4 reprovadas**, e a correção também reprovada.
- **Folha 2 — Trabalho: as 4 aprovadas** (construindo, minerando,
  carregando item, sentada na bancada).
- **Folha 3 — Combate: 1 a 3 aprovadas** (parecidas, mas no estilo);
  a 4 (recarregando) reprovada na original e **aprovada na correção**.
- **Folha 4 — Reações: 1 a 3 aprovadas**; caído original reprovado,
  **caído da correção aprovado** (no top-down é exatamente assim:
  corpo inteiro alongado no plano).
- **Locomoção v3:** a pose *recuando* está quase aprovada e serve de
  base do ciclo inteiro — espelhando ela (pose A / pose B) e alternando
  na animação, lê como andando; andando de lado e recuando são o mesmo
  ciclo mudando a relação entre direção do corpo e deslocamento.
  Não são necessários desenhos separados de locomoção.
- **Modelos de tronco:** pernas/pés quase bons; o arquétipo do tronco
  saiu da perspectiva pretendida (alongado, vista de costas) — só por
  isso não aprovados. O gráfico esquemático de correção foi descartado
  ("desandou no gráfico").

## Correção de perspectiva (exemplo do Augusto)

O exemplo do manequim de loja maciço cortado no meio, com a face do
corte pintada, é **só referência para corrigir a perspectiva do tronco** —
não é para refazer o resto. O que já está aprovado fica como está.

- Corte entre tronco superior e inferior na linha do cinto/cós, logo
  abaixo do umbigo (a cintura natural, mais fina, fica acima do umbigo);
  a barra da camiseta sobrepõe o cós para a contra-rotação não abrir fresta.
- No top-down 90°, a altura colapsa: cabeça centrada sobre os ombros
  (~36% da largura dos ombros), tronco compacto, altura vira ordem de desenho.
- Ordem de desenho proposta: sombra → pés → tronco inferior → braço de
  trás → tronco superior → acessório → braço da frente → cabeça → mãos.
- Tronco inferior segue o deslocamento; tronco superior/cabeça/braços
  seguem a mira (cabeça ~±60° antes de o tronco virar).
- Medidas de referência (Barnes, 1977, p. 208): ombros 16",
  alcance normal 15,5" (antebraço + mão), alcance máximo 26,5"
  (braço inteiro; braço superior ≈ 11").

## Decisões

- **Kotlin**, não Java (Augusto, 2026-12-18).
- Repositório **privado**, como todos os dele; local sem remote por enquanto.
- Humano criado **por camadas, primeiro a Mulher** (Augusto, 2026-12-18);
  o Homem vem depois com o que aprendermos nela.
- Ela é **trabalhadora e combatente, trocando o acessório** conforme a
  ação (Augusto, 2026-12-18): ferramenta construindo/minerando, caixa
  carregando, arma-curta atirando (funcional, dano 14, recarga 32 ticks).
  Troca por inventário/equipamento manual fica para depois.
- Cor dos assets v0.1 é placeholder de leitura; a definitiva entra depois.

## Decisões pendentes

- Como a unidade é produzida na sobrevivência (fábrica existente ou
  própria). No criativo/sandbox já tem o **Spawnador de Humanos**
  (bloco 2×2, só sandbox): spawna uma Mulher a cada 5 s, até 20 vivas.
- Sistema próprio de acessórios equipáveis (hoje a troca é automática
  pela ação) e outros acessórios além de ferramenta/caixa/arma-curta.
- Estados em jogo para agachada/sentada/cruzadas/caída (assets prontos).

## Arquivos

As folhas de poses realistas estão em `poses-realistas/`, sem alteração.
Contrato completo dos assets em `assets-src/mulher-v0.1/README.md`.
