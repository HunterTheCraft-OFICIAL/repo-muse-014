package humanos

import arc.util.Log
import mindustry.mod.Mod

/**
 * Humanos — unidades humanas articuladas em vista top-down 90°,
 * montadas por camadas (base segue o deslocamento, cima segue a mira).
 * Mod em Kotlin, decisão do Augusto em 2026-12-18.
 */
class HumanosMod : Mod() {

    override fun loadContent() {
        Log.info("Humanos: carregando conteúdo.")
        HumanosContent.load()
    }
}
