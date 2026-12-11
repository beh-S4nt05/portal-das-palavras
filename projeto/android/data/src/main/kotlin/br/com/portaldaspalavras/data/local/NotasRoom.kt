package br.com.portaldaspalavras.data.local

import androidx.room.Dao
import androidx.room.Database
import androidx.room.Entity
import androidx.room.ForeignKey
import androidx.room.Index
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.PrimaryKey
import androidx.room.Query
import androidx.room.RoomDatabase
import androidx.room.Transaction
import kotlinx.coroutines.flow.Flow

@Entity(tableName = "notes")
data class NotaEntity(
    @PrimaryKey val id: String,
    val currentRevision: Int,
    val createdAt: String,
    val updatedAt: String,
    val deletedAt: String? = null
)

@Entity(
        tableName = "note_revisions",
        primaryKeys = ["noteId", "revisionNo"],
        foreignKeys = [ForeignKey(entity = NotaEntity::class, parentColumns = ["id"], childColumns = ["noteId"], onDelete = ForeignKey.CASCADE)],
        indices = [Index(value = ["noteId"])]
    )
data class RevisaoNotaEntity(
    val noteId: String,
    val revisionNo: Int,
    val titlePt: String,
    val bodyPt: String,
    val savedAt: String
)

@Dao
abstract class NotaDao {
    @Query("SELECT * FROM notes WHERE deletedAt IS NULL ORDER BY updatedAt DESC")
    abstract fun observarAtivas(): Flow<List<NotaEntity>>

    @Query("SELECT * FROM notes WHERE id = :id LIMIT 1")
    abstract suspend fun buscar(id: String): NotaEntity?

    @Query("""SELECT r.* FROM note_revisions r JOIN notes n ON n.id = r.noteId
        WHERE n.deletedAt IS NULL AND r.revisionNo = n.currentRevision ORDER BY n.updatedAt DESC""")
    abstract fun observarUltimasRevisoes(): Flow<List<RevisaoNotaEntity>>

    @Query("SELECT * FROM note_revisions WHERE noteId = :id ORDER BY revisionNo DESC")
    abstract suspend fun historico(id: String): List<RevisaoNotaEntity>

    @Insert(onConflict = OnConflictStrategy.ABORT)
    abstract suspend fun inserirNota(nota: NotaEntity)

    @Query("UPDATE notes SET currentRevision = :revisao, updatedAt = :agora WHERE id = :id AND deletedAt IS NULL")
    abstract suspend fun atualizarRevisaoAtual(id: String, revisao: Int, agora: String): Int

    @Insert(onConflict = OnConflictStrategy.ABORT)
    abstract suspend fun inserirRevisao(revisao: RevisaoNotaEntity)

    @Query("SELECT * FROM note_revisions WHERE noteId = :id AND revisionNo = :revisionNo LIMIT 1")
    abstract suspend fun revision(id: String, revisionNo: Int): RevisaoNotaEntity?

    @Query("UPDATE notes SET deletedAt = :agora, updatedAt = :agora WHERE id = :id AND deletedAt IS NULL")
    abstract suspend fun marcarExcluida(id: String, agora: String): Int

    /** Salva revisão e ponteiro corrente na mesma transação; sem sobrescrever história. */
    @Transaction
    open suspend fun salvarEdicao(id: String, titulo: String, corpo: String, agora: String): Int {
        val anterior = buscar(id)
        require(anterior?.deletedAt == null) { "Nota excluída não pode ser editada" }
        val novaRevisao = (anterior?.currentRevision ?: 0) + 1
        if (anterior == null) {
            inserirNota(NotaEntity(id, novaRevisao, agora, agora))
        } else {
            require(atualizarRevisaoAtual(id, novaRevisao, agora) == 1) { "Não foi possível atualizar a nota" }
        }
        inserirRevisao(RevisaoNotaEntity(id, novaRevisao, titulo, corpo, agora))
        return novaRevisao
    }
}

@Entity(tableName = "favorites", indices = [Index(value = ["kind", "reference"], unique = true)])
data class FavoritoEntity(
    @PrimaryKey val id: String,
    val kind: String,
    val reference: String,
    val titlePt: String,
    val savedAt: String
)

@Dao
interface FavoritoDao {
    @Query("SELECT * FROM favorites ORDER BY savedAt DESC")
    fun observar(): Flow<List<FavoritoEntity>>
    @Query("SELECT * FROM favorites WHERE kind = :kind AND reference = :reference LIMIT 1")
    suspend fun buscar(kind: String, reference: String): FavoritoEntity?
    @Insert(onConflict = OnConflictStrategy.ABORT)
    suspend fun inserir(entity: FavoritoEntity)
    @Query("DELETE FROM favorites WHERE id = :id")
    suspend fun excluir(id: String): Int
}

@Database(entities = [NotaEntity::class, RevisaoNotaEntity::class, FavoritoEntity::class],
    version = 2, exportSchema = true)
abstract class PortalDatabase : RoomDatabase() {
    abstract fun notas(): NotaDao
    abstract fun favoritos(): FavoritoDao
}
