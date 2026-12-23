import { defineAsyncComponent } from 'vue'
import { defineClientConfig, resolveRoute } from 'vuepress/client'
import PostList from "./components/PostList.vue";
import CustomLayout from "./theme/layouts/CustomLayout.vue";
import LogList from "./components/LogList.vue";
import BookList from "./components/BookList.vue";
import StudyList from "./components/StudyList.vue";
import VtObjectPoolDemo from "./components/VtObjectPoolDemo.vue";
import IsobusFlowDemo from "./components/IsobusFlowDemo.vue";
import Footer from "./theme/Footer.vue";
import Header from "./theme/Header.vue";
import Home from "./components/home/Home.vue";
import ResumeCover from "./components/resume/ResumeCover.vue";
import TobeCover from "./components/resume/TobeCover.vue";
import GlossaryPopover from "./components/GlossaryPopover.vue";
import QuizItem from "./components/QuizItem.vue";
import QuizScore from "./components/QuizScore.vue";
import QuizExam from "./components/QuizExam.vue";
import redirects from "./data/redirects.js";

// 사전 데이터를 모두 끌고 오므로 용어 사전 쪽에서만 불러온다
const GlossaryList = defineAsyncComponent(() => import('./components/GlossaryList.vue'))

export default defineClientConfig({
    enhance({ app, router }) {
        app.component('Home', Home)
        app.component('PostList', PostList)
        app.component('LogList', LogList)
        app.component('BookList', BookList)
        app.component('StudyList', StudyList)
        app.component('VtObjectPoolDemo', VtObjectPoolDemo)
        app.component('IsobusFlowDemo', IsobusFlowDemo)
        app.component('Footer', Footer)
        app.component('Header', Header)
        app.component('ResumeCover', ResumeCover)
        app.component('TobeCover', TobeCover)
        app.component('GlossaryList', GlossaryList)
        app.component('QuizItem', QuizItem)
        app.component('QuizScore', QuizScore)
        app.component('QuizExam', QuizExam)

        router.beforeEach((to) => {
            const oldPath = to.path.replace(/\.html$/, '').replace(/\/$/, '')
            const newPath = redirects[oldPath]
            if (newPath && resolveRoute(oldPath).notFound) {
                return { path: newPath, hash: to.hash }
            }
        })

        if (typeof window !== 'undefined') {
            const loadMermaid = () => {
                if (window.mermaid) {
                    window.mermaid.run({ querySelector: 'pre.mermaid' })
                    return
                }
                const script = document.createElement('script')
                script.src = 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js'
                script.onload = () => {
                    window.mermaid.initialize({ startOnLoad: false, theme: 'default' })
                    window.mermaid.run({ querySelector: 'pre.mermaid' })
                }
                document.head.appendChild(script)
            }
            router.afterEach((to) => {
                setTimeout(loadMermaid, 100)
                const parts = to.path.split('/').filter(Boolean)
                const section = parts[0]
                // 스터디 상세 페이지: /study/{slug}/ 이상 (depth 2+)
                const isStudyChapter = section === 'study' && parts.length >= 2
                if (section === 'posts' || section === 'books' || isStudyChapter) {
                    document.body.classList.add('page-has-title')
                } else {
                    document.body.classList.remove('page-has-title')
                }
            })
        }
    },
    layouts: {
        CustomLayout,
    },
    setup() {},
    rootComponents: [GlossaryPopover],
})
