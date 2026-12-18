package humanos

object HumanosContent {

    lateinit var mulher: MulherUnitType
    lateinit var spawnadorHumanos: SpawnadorHumanosBlock

    fun load() {
        mulher = MulherUnitType("mulher")
        spawnadorHumanos = SpawnadorHumanosBlock("spawnador-humanos")
    }
}
