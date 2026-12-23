package io.github.arekde.anatoteka

import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.platform.UriHandler
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performFirstLinkClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.text.LinkAnnotation
import io.github.arekde.anatoteka.ui.AboutScreen
import io.github.arekde.anatoteka.ui.AnatotekaTheme
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35], qualifiers = "pl-w400dp-h890dp-420dpi")
class AboutTest {
    @get:Rule val rule = createComposeRule()

    @Test
    fun adresyOtwierająSięWPrzeglądarce() {
        val opened = mutableListOf<String>()
        val browser = object : UriHandler { override fun openUri(uri: String) { opened += uri } }
        rule.setContent { CompositionLocalProvider(LocalUriHandler provides browser) { AnatotekaTheme(false) { AboutScreen {} } } }
        fun open(text: String, address: String) =
            rule.onNodeWithText(text, substring = true).performScrollTo().performFirstLinkClick { (it.item as LinkAnnotation.Url).url == address }
        val links = listOf(
            "Aplikację tworzy ArekDe" to "https://github.com/ArekDe",
            "Model i rysunki są dostępne" to "https://z-anatomy.com",
            "Model i rysunki są dostępne" to "https://creativecommons.org/licenses/by-sa/4.0",
            "Kod aplikacji jest otwarty" to "https://github.com/ArekDe/anatoteka",
        )
        links.forEach { (text, address) -> open(text, address) }
        assertEquals(links.map { it.second }, opened)
    }
}
