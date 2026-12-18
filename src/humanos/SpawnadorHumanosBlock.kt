package humanos

import arc.func.Prov
import arc.util.Time
import mindustry.gen.Building
import mindustry.gen.Groups
import mindustry.type.Category
import mindustry.world.Block
import mindustry.world.meta.BuildVisibility

/**
 * Spawnador de Humanos: bloco de modo criativo/sandbox.
 * Colocou, ele spawna uma Mulher a cada 5 segundos, sem custo,
 * até 20 Mulheres do time vivas. Fábrica de sobrevivência é depois.
 */
class SpawnadorHumanosBlock(name: String) : Block(name) {

    init {
        size = 2
        category = Category.units
        buildVisibility = BuildVisibility.sandboxOnly
        update = true
        solid = true
        destructible = true
        health = 400
        buildType = Prov { SpawnadorBuilding() }
    }

    inner class SpawnadorBuilding : Building() {

        private var spawnTimer = 0f

        override fun updateTile() {
            spawnTimer += Time.delta
            if (spawnTimer < 300f) return // 5 segundos
            spawnTimer = 0f

            val alive = Groups.unit.count {
                it.team == team && it.type == HumanosContent.mulher
            }
            if (alive >= 20) return

            val unit = HumanosContent.mulher.create(team)
            // nasce na frente do bloco, virada para a direção dele
            val angle = rotation * 90f
            unit.set(
                x + arc.math.Mathf.cosDeg(angle) * 20f,
                y + arc.math.Mathf.sinDeg(angle) * 20f
            )
            unit.rotation = angle
            unit.add()
        }
    }
}
