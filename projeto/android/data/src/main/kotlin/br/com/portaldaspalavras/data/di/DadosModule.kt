package br.com.portaldaspalavras.data.di

import android.content.Context
import androidx.room.Room
import androidx.room.migration.Migration
import androidx.sqlite.db.SupportSQLiteDatabase
import br.com.portaldaspalavras.data.local.FavoritoDao
import br.com.portaldaspalavras.data.repository.*
import br.com.portaldaspalavras.domain.*
import dagger.Binds
import br.com.portaldaspalavras.data.local.NotaDao
import br.com.portaldaspalavras.data.local.PortalDatabase
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object DadosModule {
    @Provides @Singleton
    fun banco(@ApplicationContext context: Context): PortalDatabase =
        Room.databaseBuilder(context, PortalDatabase::class.java, "portal-palavras.db")
            // Migração sem eliminar notas, histórico ou favoritos.
            .addMigrations(object : Migration(1, 2) {
                override fun migrate(db: SupportSQLiteDatabase) {
                    db.execSQL("""CREATE TABLE IF NOT EXISTS `favorites` (`id` TEXT NOT NULL,
                        `kind` TEXT NOT NULL, `reference` TEXT NOT NULL,
                        `titlePt` TEXT NOT NULL, `savedAt` TEXT NOT NULL, PRIMARY KEY(`id`))""")
                    db.execSQL("CREATE UNIQUE INDEX IF NOT EXISTS `index_favorites_kind_reference` ON `favorites` (`kind`, `reference`)")
                }
            })
            .build()

    @Provides fun notas(banco: PortalDatabase): NotaDao = banco.notas()
    @Provides fun favoritos(banco: PortalDatabase): FavoritoDao = banco.favoritos()
}

@Module
@InstallIn(SingletonComponent::class)
abstract class RepositoriosModule {
    @Binds abstract fun notas(repo: RepositorioNotasRoom): RepositorioDeNotas
    @Binds abstract fun favoritos(repo: RepositorioFavoritosRoom): RepositorioDeFavoritos
    @Binds abstract fun acervo(repo: AcervoLocal): RepositorioDeAcervo
    @Binds abstract fun inspiracoes(repo: InspiracoesRemotas): RepositorioDeInspiracoes
}
