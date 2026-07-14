import { ref } from 'vue'

export interface Book {
  id: number
  title: string
  author: string
  coverUrl?: string
  icon: string
  difficulty: string
  summary: string
  keyPoints: string[]
  suitableFor: string[]
}

const DEFAULT_BOOKS: Book[] = [
  {
    id: 1, title: '富爸爸穷爸爸', author: '罗伯特·清崎', coverUrl: '/images/富爸爸穷爸爸.jpg', icon: 'account_balance', difficulty: '入门',
    summary: '本书通过作者亲身经历，对比两种截然不同的金钱观念和财务思维，揭示了富人教给孩子而穷人和中产阶级不了解的关于金钱的知识。核心理念是让钱为你工作，而不是为钱工作。',
    keyPoints: ['区分资产与负债，持续积累能产生现金流的资产', '财商教育的重要性远超学校教育', '克服恐惧和懒惰，勇于尝试投资实践'],
    suitableFor: ['理财入门者', '大学生及职场新人', '希望改变财务观念的人'],
  },
  {
    id: 2, title: '一本书读懂金融常识', author: '李昊轩', coverUrl: '/images/一本书读懂金融常识.jpg', icon: 'school', difficulty: '入门',
    summary: '本书以通俗易懂的语言系统介绍了金融学的基本概念和原理，涵盖货币、银行、股票、基金、保险、外汇等核心领域，帮助读者快速建立金融知识框架。',
    keyPoints: ['全面覆盖金融各领域基础知识体系', '用生活案例解释复杂金融概念', '帮助建立系统的金融思维框架'],
    suitableFor: ['金融零基础读者', '非金融专业学生', '想了解理财基础的上班族'],
  },
  {
    id: 3, title: '聪明的投资者', author: '本杰明·格雷厄姆', coverUrl: '/images/聪明的投资者.jpg', icon: 'psychology', difficulty: '进阶',
    summary: '被誉为"投资圣经"的经典之作，系统阐述了价值投资的核心理念，强调安全边际、市场先生理论，教导投资者如何在波动的市场中保持理性并获得长期收益。',
    keyPoints: ['安全边际原则：以低于内在价值的价格买入', '区分投资与投机，坚持长期价值投资', '利用"市场先生"的情绪波动寻找机会'],
    suitableFor: ['有一定投资经验的进阶学习者', '价值投资理念追随者', '希望建立长期投资体系的人'],
  },
  {
    id: 4, title: '货币金融学', author: '弗雷德里克·米什金', coverUrl: '/images/货币金融学.jpg', icon: 'account_balance_wallet', difficulty: '中级',
    summary: '全球广泛使用的货币银行学教材，系统讲解了金融体系、利率决定、货币政策、国际金融等核心内容，帮助读者深入理解货币与金融市场的运行机制。',
    keyPoints: ['深入理解利率、汇率的决定机制', '掌握中央银行货币政策的传导路径', '了解金融危机的成因与防范措施'],
    suitableFor: ['金融专业学生', '银行从业人员', '对宏观经济感兴趣的读者'],
  },
  {
    id: 5, title: '世界是部金融史', author: '陈雨露', coverUrl: '/images/世界是部金融史.jpg', icon: 'history_edu', difficulty: '中级',
    summary: '本书以金融视角重新解读世界历史，从古罗马到现代华尔街，揭示了金融力量如何推动文明进程、改变国家命运。',
    keyPoints: ['从历史维度理解金融创新的驱动力', '认识金融危机的周期性规律', '理解金融与政治、战争的深层关联'],
    suitableFor: ['历史爱好者', '金融从业者拓展视野', '对金融演变感兴趣的读者'],
  },
  {
    id: 6, title: '资本金融学', author: '黄达', coverUrl: '/images/资本金融学.jpg', icon: 'trending_up', difficulty: '进阶',
    summary: '中国金融学科的奠基性教材，全面系统地阐述了货币、信用、银行、金融市场、国际金融、金融监管等理论体系。',
    keyPoints: ['系统掌握中国金融体系的理论框架', '理解货币供给与需求的均衡机制', '了解中国金融改革与监管的演进逻辑'],
    suitableFor: ['金融学专业学生', '考研备考者', '金融行业从业人员'],
  },
]

const STORAGE_KEY = 'book_list'

export function useBooks() {
  const books = ref<Book[]>([])

  const load = () => {
    const stored = localStorage.getItem(STORAGE_KEY)
    if (stored) {
      books.value = JSON.parse(stored)
    } else {
      books.value = [...DEFAULT_BOOKS]
      save()
    }
  }

  const save = () => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(books.value))
  }

  const addBook = (book: Omit<Book, 'id'>) => {
    books.value.push({ ...book, id: Date.now() })
    save()
  }

  const updateBook = (id: number, data: Partial<Book>) => {
    const idx = books.value.findIndex(b => b.id === id)
    if (idx !== -1) {
      books.value[idx] = { ...books.value[idx], ...data }
      save()
    }
  }

  const removeBook = (id: number) => {
    books.value = books.value.filter(b => b.id !== id)
    save()
  }

  load()

  return { books, load, save, addBook, updateBook, removeBook }
}
