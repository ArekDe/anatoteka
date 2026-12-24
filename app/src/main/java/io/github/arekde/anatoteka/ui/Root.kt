package io.github.arekde.anatoteka.ui

import androidx.annotation.DrawableRes
import androidx.annotation.StringRes
import androidx.compose.foundation.layout.consumeWindowInsets
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import io.github.arekde.anatoteka.AppViewModel
import io.github.arekde.anatoteka.R

private data class Tab(val route: String, @param:StringRes val label: Int, @param:DrawableRes val icon: Int)

private val tabs = listOf(
    Tab("atlas", R.string.tab_atlas, R.drawable.ic_atlas),
    Tab("fiszki", R.string.tab_cards, R.drawable.ic_cards),
    Tab("quiz", R.string.tab_quiz, R.drawable.ic_quiz),
    Tab("postepy", R.string.tab_progress, R.drawable.ic_progress),
)

@Composable
fun AnatotekaRoot(vm: AppViewModel, onLanguage: (String) -> Unit) {
    val nav = rememberNavController()
    val route = nav.currentBackStackEntryAsState().value?.destination?.route
    val dashboard by vm.dashboard.collectAsStateWithLifecycle()
    val openSettings = { nav.navigate("ustawienia") { launchSingleTop = true } }

    Scaffold(
        bottomBar = {
            // Podczas nauki i oglądania mięśnia pasek tylko zabierałby miejsce.
            if (route == null || tabs.any { it.route == route }) NavigationBar {
                tabs.forEach { tab ->
                    NavigationBarItem(
                        selected = route == tab.route,
                        onClick = {
                            nav.navigate(tab.route) {
                                popUpTo(nav.graph.findStartDestination().id) { saveState = true }
                                launchSingleTop = true
                                restoreState = true
                            }
                        },
                        icon = { AppIcon(tab.icon, null) },
                        label = { Text(stringResource(tab.label)) },
                    )
                }
            }
        },
    ) { padding ->
        NavHost(nav, startDestination = "atlas", Modifier.padding(padding).consumeWindowInsets(padding)) {
            composable("atlas") { AtlasScreen(vm.content, openSettings) { nav.navigate(it) } }
            composable("miesien/{id}") { entry ->
                val muscle = vm.content.muscle(entry.arguments?.getString("id").orEmpty())
                val variant by vm.variant.collectAsStateWithLifecycle()
                if (muscle != null) MuscleScreen(vm.content, muscle, variant, vm::setVariant, onPage = { nav.navigate(it) }, onBack = { nav.popBackStack() })
            }
            composable("kosc/{id}") { entry ->
                val bone = vm.content.bone(entry.arguments?.getString("id").orEmpty())
                val variant by vm.variant.collectAsStateWithLifecycle()
                if (bone != null) BoneScreen(vm.content, bone, variant, vm::setVariant, onPage = { nav.navigate(it) }, onBack = { nav.popBackStack() })
            }
            composable("staw/{id}") { entry ->
                val joint = vm.content.joint(entry.arguments?.getString("id").orEmpty())
                val variant by vm.variant.collectAsStateWithLifecycle()
                if (joint != null) JointScreen(vm.content, joint, variant, vm::setVariant, onPage = { nav.navigate(it) }, onBack = { nav.popBackStack() })
            }
            composable("nerw/{id}") { entry ->
                val nerve = vm.content.nerve(entry.arguments?.getString("id").orEmpty())
                val variant by vm.variant.collectAsStateWithLifecycle()
                if (nerve != null) NerveScreen(vm.content, nerve, variant, vm::setVariant, onPage = { nav.navigate(it) }, onBack = { nav.popBackStack() })
            }
            composable("naczynie/{id}") { entry ->
                val vessel = vm.content.vessel(entry.arguments?.getString("id").orEmpty())
                val variant by vm.variant.collectAsStateWithLifecycle()
                if (vessel != null) VesselScreen(vm.content, vessel, variant, vm::setVariant, onPage = { nav.navigate(it) }, onBack = { nav.popBackStack() })
            }
            composable("narzad/{id}") { entry ->
                val organ = vm.content.organ(entry.arguments?.getString("id").orEmpty())
                val variant by vm.variant.collectAsStateWithLifecycle()
                if (organ != null) OrganScreen(vm.content, organ, variant, vm::setVariant, onPage = { nav.navigate(it) }, onBack = { nav.popBackStack() })
            }
            composable("model/{kind}/{id}") { entry ->
                val topic = remember(entry) { Topic.of(vm.content, "${entry.arguments?.getString("kind")}/${entry.arguments?.getString("id")}") }
                val variant by vm.variant.collectAsStateWithLifecycle()
                if (topic != null) Model3DScreen(vm.content, topic, variant, vm::setVariant, onPage = { nav.navigate(it) }, onBack = { nav.popBackStack() })
            }
            composable("fiszki") {
                DecksScreen(vm.content, dashboard, openSettings, onNewPerDay = vm::setNewPerDay) { group ->
                    vm.startStudy(group)
                    nav.navigate("nauka")
                }
            }
            composable("nauka") {
                val state by vm.study.collectAsStateWithLifecycle()
                // Po zmianie języka albo zamknięciu aplikacji przez system nie ma już otwartej fiszki.
                LaunchedEffect(state == null) { if (state == null) nav.popBackStack("fiszki", inclusive = false) }
                state?.let { StudyScreen(vm.content, it, onReveal = vm::reveal, onRate = vm::rate, onClose = { nav.popBackStack() }) }
            }
            composable("quiz") {
                QuizSetupScreen(vm.content, openSettings) { groups ->
                    vm.startQuiz(groups)
                    nav.navigate("pytania")
                }
            }
            composable("pytania") {
                val state by vm.quiz.collectAsStateWithLifecycle()
                LaunchedEffect(state == null) { if (state == null) nav.popBackStack("quiz", inclusive = false) }
                state?.let { quiz ->
                    QuizScreen(
                        vm.content, quiz,
                        onAnswer = vm::answer, onNext = vm::nextQuestion,
                        onMuscle = { nav.navigate("miesien/$it") },
                        onClose = { nav.popBackStack("quiz", inclusive = false) },
                    )
                }
            }
            composable("postepy") { ProgressScreen(vm.content, dashboard, openSettings) }
            composable("ustawienia") {
                var language by remember { mutableStateOf(vm.language) }
                val variant by vm.variant.collectAsStateWithLifecycle()
                val newPerDay by vm.newPerDay.collectAsStateWithLifecycle()
                SettingsScreen(
                    language, variant, newPerDay,
                    onLanguage = { language = it; onLanguage(it) }, onVariant = vm::setVariant, onNewPerDay = vm::setNewPerDay,
                    onAbout = { nav.navigate("o_aplikacji") }, onBack = { nav.popBackStack() },
                )
            }
            composable("o_aplikacji") { AboutScreen { nav.popBackStack() } }
        }
    }
}
