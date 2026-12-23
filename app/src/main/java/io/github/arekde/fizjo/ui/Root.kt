package io.github.arekde.fizjo.ui

import androidx.compose.foundation.layout.consumeWindowInsets
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import io.github.arekde.fizjo.AppViewModel
import io.github.arekde.fizjo.R

private data class Tab(val route: String, val label: String, val icon: Int)

private val tabs = listOf(
    Tab("atlas", "Atlas", R.drawable.ic_atlas),
    Tab("fiszki", "Fiszki", R.drawable.ic_cards),
    Tab("quiz", "Quiz", R.drawable.ic_quiz),
    Tab("postepy", "Postępy", R.drawable.ic_progress),
)

@Composable
fun FizjoRoot(vm: AppViewModel) {
    val nav = rememberNavController()
    val route = nav.currentBackStackEntryAsState().value?.destination?.route
    val dashboard by vm.dashboard.collectAsStateWithLifecycle()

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
                        label = { Text(tab.label) },
                    )
                }
            }
        },
    ) { padding ->
        NavHost(nav, startDestination = "atlas", Modifier.padding(padding).consumeWindowInsets(padding)) {
            composable("atlas") { AtlasScreen(vm.content) { nav.navigate("miesien/$it") } }
            composable("miesien/{id}") { entry ->
                val muscle = vm.content.muscle(entry.arguments?.getString("id").orEmpty())
                if (muscle != null) MuscleScreen(vm.content, muscle, onBack = { nav.popBackStack() })
            }
            composable("fiszki") {
                DecksScreen(vm.content, dashboard, onNewPerDay = vm::setNewPerDay) { group ->
                    vm.startStudy(group)
                    nav.navigate("nauka")
                }
            }
            composable("nauka") {
                val state by vm.study.collectAsStateWithLifecycle()
                StudyScreen(vm.content, state, onReveal = vm::reveal, onRate = vm::rate, onClose = { nav.popBackStack() })
            }
            composable("quiz") {
                QuizSetupScreen(vm.content) { groups ->
                    vm.startQuiz(groups)
                    nav.navigate("pytania")
                }
            }
            composable("pytania") {
                val state by vm.quiz.collectAsStateWithLifecycle()
                QuizScreen(
                    vm.content, state,
                    onAnswer = vm::answer, onNext = vm::nextQuestion,
                    onMuscle = { nav.navigate("miesien/$it") },
                    onClose = { nav.popBackStack("quiz", inclusive = false) },
                )
            }
            composable("postepy") { ProgressScreen(vm.content, dashboard) { nav.navigate("o_aplikacji") } }
            composable("o_aplikacji") { AboutScreen { nav.popBackStack() } }
        }
    }
}
