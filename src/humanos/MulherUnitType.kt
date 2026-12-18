package humanos

import arc.Core
import arc.func.Prov
import arc.graphics.g2d.Draw
import arc.graphics.g2d.TextureRegion
import arc.math.Mathf
import mindustry.content.Fx
import mindustry.entities.bullet.BasicBulletType
import mindustry.gen.MechUnit
import mindustry.gen.Mechc
import mindustry.gen.Unit
import mindustry.type.UnitType
import mindustry.type.Weapon

/**
 * A Mulher: primeira unidade humana, desenhada por camadas a 90° de cima.
 *
 * - Base (pernas, pés, tronco inferior): gira com o deslocamento
 *   ([MechUnit.baseRotation]) e alterna andando-a / andando-b.
 * - Cima (tronco superior, braços, cabeça): gira com a mira
 *   ([Unit.rotation]); a pose muda com o estado (parada, braços à
 *   frente construindo/minerando, carregando, mirando).
 * - Máscara de equipe (ombros + faixa das costas) tingida com a cor
 *   do time, por cima da camada de cima.
 *
 * Sprites: frente para cima do PNG, pivô no centro, canvas de 96 px
 * = 1,40 m. Gerados por tools/gerar_assets_mulher.py a partir do
 * modelo feminino rigado (escala oficial 1,75 m).
 */
class MulherUnitType(name: String) : UnitType(name) {

    private lateinit var baseParada: TextureRegion
    private lateinit var baseAndandoA: TextureRegion
    private lateinit var baseAndandoB: TextureRegion
    private lateinit var cimaParada: TextureRegion
    private lateinit var cimaBracosFrente: TextureRegion
    private lateinit var cimaCarregando: TextureRegion
    private lateinit var cimaMirando: TextureRegion
    private lateinit var cellParada: TextureRegion
    private lateinit var cellBracosFrente: TextureRegion
    private lateinit var cellCarregando: TextureRegion
    private lateinit var cellMirando: TextureRegion
    private lateinit var ferramenta: TextureRegion
    private lateinit var caixa: TextureRegion

    init {
        constructor = Prov { MechUnit.create() }
        speed = 0.55f
        rotateSpeed = 6f
        baseRotateSpeed = 5f
        health = 200f
        armor = 0f
        hitSize = 9f
        buildSpeed = 0.6f
        mineSpeed = 3f
        mineTier = 1
        itemCapacity = 30
        canBoost = false
        drawCell = false // a máscara de equipe é desenhada junto da cima
        mechStride = 0.6f
        range = 150f

        // Combatente com o acessório arma-curta (decisão 2026-12-18:
        // trabalhadora e combatente, trocando o acessório pela ação).
        // O sprite é o canvas inteiro alinhado ao centro, como as camadas.
        weapons.add(Weapon("humanos-mulher-arma-curta").apply {
            x = 0f
            y = 0f
            shootY = 10f
            reload = 32f
            mirror = false
            top = false
            rotate = false
            ejectEffect = Fx.none
            bullet = BasicBulletType(3.6f, 14f).apply {
                width = 5f
                height = 8f
                lifetime = 42f
            }
        })
    }

    override fun load() {
        super.load()
        baseParada = Core.atlas.find("humanos-mulher-base-parada")
        baseAndandoA = Core.atlas.find("humanos-mulher-base-andando-a")
        baseAndandoB = Core.atlas.find("humanos-mulher-base-andando-b")
        cimaParada = Core.atlas.find("humanos-mulher-cima-parada")
        cimaBracosFrente = Core.atlas.find("humanos-mulher-cima-bracos-frente")
        cimaCarregando = Core.atlas.find("humanos-mulher-cima-carregando")
        cimaMirando = Core.atlas.find("humanos-mulher-cima-mirando")
        cellParada = Core.atlas.find("humanos-mulher-cell-parada")
        cellBracosFrente = Core.atlas.find("humanos-mulher-cell-bracos-frente")
        cellCarregando = Core.atlas.find("humanos-mulher-cell-carregando")
        cellMirando = Core.atlas.find("humanos-mulher-cell-mirando")
        ferramenta = Core.atlas.find("humanos-mulher-ferramenta")
        caixa = Core.atlas.find("humanos-mulher-caixa")
    }

    /** Pernas/pés: substituem as pernas de mech do desenho padrão. */
    override fun drawMech(mech: Mechc) {
        val unit = mech as Unit
        val moving = unit.vel.len() > 0.01f
        val base = when {
            !moving -> baseParada
            Mathf.sin(mech.walkTime()) >= 0f -> baseAndandoA
            else -> baseAndandoB
        }
        // sprite com a frente para cima: rotação do jogo - 90
        Draw.rect(base, unit.x, unit.y, mech.baseRotation() - 90f)
    }

    /** Tronco/braços/cabeça + máscara de equipe, seguindo a mira. */
    override fun drawBody(unit: Unit) {
        val (cima, cell) = when {
            unit.isShooting -> cimaMirando to cellMirando
            unit.isBuilding || unit.mineTile != null -> cimaBracosFrente to cellBracosFrente
            unit.hasItem() -> cimaCarregando to cellCarregando
            else -> cimaParada to cellParada
        }
        Draw.rect(cima, unit.x, unit.y, unit.rotation - 90f)
        // acessório troca com a ação; atirando, quem desenha a
        // arma-curta é o sistema de armas (ela atira de verdade)
        when {
            unit.isBuilding || unit.mineTile != null ->
                Draw.rect(ferramenta, unit.x, unit.y, unit.rotation - 90f)
            unit.hasItem() && !unit.isShooting ->
                Draw.rect(caixa, unit.x, unit.y, unit.rotation - 90f)
        }
        Draw.color(unit.team.color)
        Draw.rect(cell, unit.x, unit.y, unit.rotation - 90f)
        Draw.color()
    }
}
