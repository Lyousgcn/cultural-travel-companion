import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('./views/Login.vue'),
    },
    {
      path: '/register',
      name: 'Register',
      component: () => import('./views/Register.vue'),
    },
    {
      path: '/',
      component: () => import('./layout/MainLayout.vue'),
      children: [
        {
          path: '',
          name: 'Chat',
          component: () => import('./views/Chat.vue'),
        },
        {
          path: 'kb',
          name: 'KBManagement',
          component: () => import('./views/KBManagement.vue'),
        },
        {
          path: 'kb/:id',
          name: 'KBPreview',
          component: () => import('./views/KBPreview.vue'),
        },
      ],
    },
  ],
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (to.name !== 'Login' && to.name !== 'Register' && !token) {
    next({ name: 'Login' })
  } else {
    next()
  }
})

export default router
