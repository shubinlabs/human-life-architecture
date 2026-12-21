import { authors, books, chapterArticles, chapterGroups, pageTitles } from './data/content.js';
import { AuthorPopover } from './ui/author-popover.js';
import { renderPage, getBookTitle, setArticle02HtmlV050 } from './ui/renderers.js?v=20261222-01';
import { ThemeController } from './ui/theme-controller.js';
import { Toast } from './ui/toast.js';
import { SidebarController } from './ui/sidebar-controller.js';
import { ReaderSettings } from './ui/reader-settings.js';
import { ReadingProgress } from './ui/reading-progress.js?v=20261220-01';
import { ArticleEditor } from './ui/article-editor.js';
import { downloadArticlePdf } from './ui/article-pdf.js';

const PAGE_IDS = new Set(Object.keys(pageTitles));
const ARTICLE_02_VERSIONS = new Set(['0.2.0', '0.3.0', '0.4.0', '0.5.0']);
const DEFAULT_ARTICLE_02_VERSION = '0.5.0';
const INTERACTIVE_SELECTOR = '[data-page], [data-book], [data-chapter], [data-article], [data-author], [data-author-view], [data-toast], [data-download-pdf]';

/**
 * Application coordinator.
 * Owns navigation state and delegates focused responsibilities to UI modules.
 */
class ArchitectureApp {
  constructor() {
    this.content = this.getRequiredElement('content');
    this.breadcrumbs = this.getRequiredElement('breadcrumbs');
    this.searchInput = this.getRequiredElement('searchInput');
    this.toast = new Toast(this.getRequiredElement('toast'));
    this.readerSettings = new ReaderSettings();
    this.readingProgress = new ReadingProgress();
    this.articleEditor = null;
    this.lastProgressWrite = 0;
    this.progressFramePending = false;
    const initialUrl = new URL(window.location.href);
    const initialArticleId = initialUrl.searchParams.get('article');
    const initialArticleOpen = ['01-02', '01-03'].includes(initialArticleId);
    const requestedVersion = initialUrl.searchParams.get('version');
    const initialArticleVersion = ARTICLE_02_VERSIONS.has(requestedVersion) ? requestedVersion : DEFAULT_ARTICLE_02_VERSION;

    let authorViewMode = 'large';
    try {
      const savedAuthorView = localStorage.getItem('hla-author-view');
      if (savedAuthorView === 'compact' || savedAuthorView === 'large') authorViewMode = savedAuthorView;
    } catch {
      // Storage can be unavailable in private or restricted browsing contexts.
    }

    this.state = {
      authorViewMode,
      currentPage: initialArticleOpen ? 'article' : 'home',
      currentBook: '01',
      currentChapter: 0,
      currentArticle: initialArticleOpen ? initialArticleId : '01-01',
      currentArticleVersion: initialArticleVersion,
      selectedAuthor: 'vygotsky',
      readingProgress: this.readingProgress.getSnapshot(),
    };

    this.authorPopover = new AuthorPopover({
      onDetails: (authorId) => this.openAuthorProfile(authorId),
    });
    this.themeController = new ThemeController([
      this.getRequiredElement('themeToggle'),
      this.getRequiredElement('mobileTheme'),
    ]);
    this.sidebar = new SidebarController({
      sidebar: this.getRequiredElement('sidebar'),
      toggleButton: this.getRequiredElement('sidebarToggle'),
      closeButton: this.getRequiredElement('sidebarClose'),
      backdrop: this.getRequiredElement('sidebarBackdrop'),
    });

    this.bindEvents();
    this.render();
    if (initialArticleOpen) {
      this.syncArticleUrl(false);
      const location = this.getCurrentReadingLocation();
      this.readingProgress.markStarted(location);
      this.state.readingProgress = this.readingProgress.getSnapshot();
      this.render();
      this.restoreReadingPosition(location);
    }
  }

  getRequiredElement(id) {
    const element = document.getElementById(id);
    if (!element) throw new Error(`Не найден обязательный элемент интерфейса: #${id}`);
    return element;
  }

  bindEvents() {
    document.addEventListener('click', (event) => this.handleDocumentClick(event));
    document.addEventListener('change', (event) => {
      const selector = event.target.closest('[data-article-version-select]');
      if (selector) this.changeArticleVersion(selector.value);
    });
    window.addEventListener('popstate', () => this.handleArticleVersionPopstate());
    window.addEventListener('scroll', () => this.handleReadingScroll(), { passive: true });
    window.addEventListener('pagehide', () => this.persistReadingPosition());
    this.getRequiredElement('searchForm').addEventListener('submit', (event) => {
      event.preventDefault();
      this.handleSearch();
    });
    this.getRequiredElement('loginButton').addEventListener('click', () => {
      this.toast.show('Личный кабинет появится на следующем этапе разработки.');
    });

    document.addEventListener('keydown', (event) => {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault();
        this.searchInput.focus();
      }
    });
  }

  handleDocumentClick(event) {
    const control = event.target.closest(INTERACTIVE_SELECTOR);
    if (!control) return;

    if (this.articleEditor?.isEditing && control.closest('[data-editable-article]')) {
      return;
    }

    if (control.hasAttribute('data-author-view')) {
      const nextMode = control.dataset.authorView;
      if (nextMode === 'compact' || nextMode === 'large') {
        this.state.authorViewMode = nextMode;
        try {
          localStorage.setItem('hla-author-view', nextMode);
        } catch {
          // The current session still updates when persistent storage is unavailable.
        }
        this.render();
      }
      return;
    }

    if (control.hasAttribute('data-author')) {
      event.preventDefault();
      this.authorPopover.open(control.dataset.author, control);
      return;
    }

    if (control.hasAttribute('data-resume-reading')) {
      event.preventDefault();
      this.resumeReading();
      return;
    }

    if (control.hasAttribute('data-page')) {
      event.preventDefault();
      this.navigate(control.dataset.page);
      return;
    }

    if (control.hasAttribute('data-book')) {
      this.persistReadingPosition();
      this.state.currentBook = control.dataset.book;
      this.navigate('book', false);
      return;
    }

    if (control.hasAttribute('data-chapter')) {
      this.persistReadingPosition();
      this.state.currentChapter = Number(control.dataset.chapter);
      this.navigate('chapter', false);
      return;
    }

    if (control.hasAttribute('data-article')) {
      this.persistReadingPosition();
      this.state.currentArticle = control.dataset.article;
      if (this.state.currentArticle === '01-02' && ARTICLE_02_VERSIONS.has(control.dataset.articleVersionValue)) this.state.currentArticleVersion = control.dataset.articleVersionValue;
      this.navigate('article', false);
      return;
    }

    if (control.hasAttribute('data-download-pdf')) {
      event.preventDefault();
      this.handleArticlePdfDownload();
      return;
    }

    if (control.hasAttribute('data-toast')) {
      this.toast.show(control.dataset.toast);
    }
  }

  async handleArticlePdfDownload() {
    const article = this.content.querySelector('.article-main');
    const body = article?.querySelector('.article-body');
    const title = this.content.querySelector('.page-intro .page-title')?.textContent?.trim();
    const lead = this.content.querySelector('.page-intro .page-lead')?.textContent?.trim() || '';
    const meta = [...(article?.querySelector('.article-meta')?.children || [])].map((item) => item.textContent.trim()).filter(Boolean).join(' · ');
    if (!body || !title) { this.toast.show('Не удалось подготовить содержимое статьи для PDF.'); return; }
    const button = this.content.querySelector('[data-download-pdf]');
    if (button) { button.disabled = true; button.setAttribute('aria-busy', 'true'); button.dataset.originalLabel = button.innerHTML; button.innerHTML = '<span aria-hidden="true">…</span> Подготовка PDF'; }
    try { await downloadArticlePdf({ title, lead, meta, articleElement: body }); this.toast.show('PDF-файл статьи подготовлен и загружается.'); }
    catch (error) { console.error('Не удалось сформировать PDF статьи:', error); this.toast.show('Не удалось сформировать PDF. Проверьте подключение и повторите попытку.'); }
    finally { if (button) { button.disabled = false; button.removeAttribute('aria-busy'); button.innerHTML = button.dataset.originalLabel || '<span aria-hidden="true">↓</span> Скачать PDF'; delete button.dataset.originalLabel; } }
  }
  navigate(pageId, persistCurrent = true) {
    if (!PAGE_IDS.has(pageId)) return;

    if (persistCurrent) this.persistReadingPosition();
    this.authorPopover.close({ restoreFocus: false });
    this.state.currentPage = pageId;
    this.syncArticleUrl(false);
    this.sidebar.closeAfterNavigation();
    const location = this.getCurrentReadingLocation();
    if (location) this.readingProgress.markStarted(location);
    this.render();
    if (location) this.restoreReadingPosition(location);
    else window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  getCurrentReadingLocation() {
    const page = this.state.currentPage;
    if (!['book', 'chapter', 'article'].includes(page)) return null;
    const location = {
      page,
      bookId: this.state.currentBook,
      chapterIndex: this.state.currentChapter,
    };
    if (page === 'article') {
      location.articleId = this.state.currentArticle;
      location.chapterIndex = 0;
      location.title = chapterArticles.find((item) => item.id === this.state.currentArticle)?.title || 'Статья';
      if (this.state.currentArticle === '01-02') location.version = this.state.currentArticleVersion || DEFAULT_ARTICLE_02_VERSION;
    } else if (page === 'chapter') {
      location.title = chapterGroups.flatMap((group) => group.chapters)[this.state.currentChapter] || 'Глава';
    } else {
      location.title = getBookTitle(this.state.currentBook);
    }
    return location;
  }

  syncArticleUrl(push = false) {
    const url = new URL(window.location.href);
    if (this.state.currentPage === 'article' && ['01-02', '01-03'].includes(this.state.currentArticle)) {
      url.searchParams.set('article', this.state.currentArticle);
      if (this.state.currentArticle === '01-02') url.searchParams.set('version', this.state.currentArticleVersion || DEFAULT_ARTICLE_02_VERSION);
      else url.searchParams.delete('version');
    } else { url.searchParams.delete('article'); url.searchParams.delete('version'); }
    const nextUrl = `${url.pathname}${url.search}${url.hash}`;
    if (push) window.history.pushState({}, '', nextUrl); else window.history.replaceState({}, '', nextUrl);
  }

  changeArticleVersion(version) {
    if (!ARTICLE_02_VERSIONS.has(version) || version === this.state.currentArticleVersion) return;
    this.persistReadingPosition(); this.state.currentArticleVersion = version; this.syncArticleUrl(true);
    const location = this.getCurrentReadingLocation();
    if (location) this.readingProgress.markStarted(location);
    this.state.readingProgress = this.readingProgress.getSnapshot(); this.render();
    if (location) this.restoreReadingPosition(location);
  }

  handleArticleVersionPopstate() {
    const url = new URL(window.location.href);
    const articleId = url.searchParams.get('article');
    if (['01-02', '01-03'].includes(articleId)) {
      const version = url.searchParams.get('version');
      this.state.currentPage = 'article'; this.state.currentArticle = articleId;
      if (articleId === '01-02') this.state.currentArticleVersion = ARTICLE_02_VERSIONS.has(version) ? version : DEFAULT_ARTICLE_02_VERSION;
    } else if (this.state.currentPage === 'article' && ['01-02', '01-03'].includes(this.state.currentArticle)) this.state.currentPage = 'home';
    else return;
    this.render(); const location = this.getCurrentReadingLocation();
    if (location) this.restoreReadingPosition(location); else window.scrollTo({ top: 0, behavior: 'auto' });
  }

  resumeReading() {
    const location = this.readingProgress.getLastLocation();
    if (!location) return;
    this.state.currentBook = location.bookId || '01';
    this.state.currentChapter = Number(location.chapterIndex) || 0;
    if (location.articleId) this.state.currentArticle = location.articleId;
    if (location.articleId === '01-02' && ARTICLE_02_VERSIONS.has(location.version)) this.state.currentArticleVersion = location.version;
    this.state.currentPage = location.page;
    this.syncArticleUrl(false);
    this.sidebar.closeAfterNavigation();
    this.render();
    this.restoreReadingPosition(location);
  }

  restoreReadingPosition(location) {
    const ratio = this.readingProgress.getScrollRatio(location);
    window.requestAnimationFrame(() => window.requestAnimationFrame(() => {
      const maxScroll = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
      window.scrollTo({ top: Math.round(maxScroll * ratio), behavior: 'auto' });
    }));
  }

  handleReadingScroll() {
    if (this.progressFramePending) return;
    this.progressFramePending = true;
    window.requestAnimationFrame(() => {
      this.progressFramePending = false;
      if (Date.now() - this.lastProgressWrite < 400) return;
      this.persistReadingPosition();
    });
  }

  persistReadingPosition() {
    const location = this.getCurrentReadingLocation();
    if (!location) return;
    const maxScroll = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
    const scrollRatio = maxScroll > 0 ? window.scrollY / maxScroll : 0;
    let progress = null;
    if (location.page === 'article') {
      const body = this.content.querySelector('.article-body');
      if (body) {
        const rect = body.getBoundingClientRect();
        const visible = Math.max(0, Math.min(rect.height, window.innerHeight - rect.top));
        progress = rect.height > 0 ? (visible / rect.height) * 100 : 0;
      }
    }
    this.readingProgress.savePosition(location, { scrollRatio, scrollY: window.scrollY, progress });
    this.lastProgressWrite = Date.now();
    this.state.readingProgress = this.readingProgress.getSnapshot();
    this.refreshProgressUI();
  }

  refreshProgressUI() {
    const snapshot = this.readingProgress.getSnapshot();
    document.querySelectorAll('[data-progress-kind][data-progress-id]').forEach((element) => {
      const kind = element.dataset.progressKind;
      const id = element.dataset.progressId;
      const record = kind === 'article' ? snapshot.articles[id]
        : kind === 'chapter' ? snapshot.chapters[id]
          : snapshot.books[id];
      if (!record?.started) return;
      const fill = element.querySelector('[data-progress-fill]');
      const label = element.querySelector('[data-progress-label]');
      if (fill) fill.style.width = `${record.progress || 0}%`;
      if (label) label.textContent = `${record.progress || 0}%`;
    });
  }

  openAuthorProfile(authorId) {
    this.state.selectedAuthor = authorId;
    this.navigate('author');
  }

  render() {
    this.state.readingProgress = this.readingProgress.getSnapshot();
    this.content.innerHTML = renderPage(this.state);
    this.updateBreadcrumbs();
    this.updateNavigation();
    this.articleEditor = null;

    if (this.state.currentPage === 'article') {
      const articleElement = this.content.querySelector('[data-editable-article]');
      const toolbar = this.content.querySelector('#articleEditorToolbar');
      const toggleButton = this.content.querySelector('#articleEditToggle');
      if (articleElement && toolbar && toggleButton) {
        this.articleEditor = new ArticleEditor({ articleElement, toolbar, toggleButton, toast: (message) => this.toast.show(message) });
      }
      this.readerSettings.syncControls();
    }
  }

  updateBreadcrumbs() {
    const chapterTitles = chapterGroups.flatMap((group) => group.chapters);
    const title = this.state.currentPage === 'book'
      ? getBookTitle(this.state.currentBook)
      : this.state.currentPage === 'chapter'
        ? (chapterTitles[this.state.currentChapter] ?? pageTitles.chapter)
        : this.state.currentPage === 'article'
          ? (chapterArticles.find((article) => article.id === this.state.currentArticle)?.title ?? pageTitles.article)
          : pageTitles[this.state.currentPage];

    this.breadcrumbs.replaceChildren();
    const libraryLabel = document.createElement('span');
    libraryLabel.textContent = 'Открытая библиотека';
    const separator = document.createElement('span');
    separator.className = 'crumb-separator';
    separator.setAttribute('aria-hidden', 'true');
    separator.textContent = '/';
    const currentLabel = document.createElement('strong');
    currentLabel.textContent = title;
    this.breadcrumbs.append(libraryLabel, separator, currentLabel);
  }

  updateNavigation() {
    const isLibraryContext = ['library', 'book', 'chapter', 'article'].includes(this.state.currentPage);

    document.querySelectorAll('[data-nav-page]').forEach((item) => {
      const isActive = item.dataset.navPage === this.state.currentPage
        || (isLibraryContext && item.dataset.navPage === 'library');
      item.classList.toggle('is-active', isActive);
      if (isActive) item.setAttribute('aria-current', 'page');
      else item.removeAttribute('aria-current');
    });
  }

  handleSearch() {
    const query = this.searchInput.value.trim().toLocaleLowerCase('ru');
    if (!query) return;

    const matchingBook = books.find((book) => book.title.toLocaleLowerCase('ru').includes(query));
    if (matchingBook) {
      this.persistReadingPosition();
      this.state.currentBook = matchingBook.id;
      this.navigate('book', false);
      return;
    }

    const matchingAuthor = authors.find((author) => (
      author.name.toLocaleLowerCase('ru').includes(query)
      || author.tradition.toLocaleLowerCase('ru').includes(query)
    ));

    if (matchingAuthor) {
      this.navigate('authors');
      this.authorPopover.open(matchingAuthor.id);
      return;
    }

    this.toast.show('В демонстрационном каталоге совпадений не найдено.');
  }
}

async function loadArticle02V050() {
  const response = await fetch(new URL('../content/books/01-philosophy/part-01/chapter-01/01-02-scientific-and-philosophical-knowledge.md?v=20261222-01', import.meta.url));
  if (!response.ok) throw new Error(`Не удалось загрузить редакцию 0.5.0: HTTP ${response.status}`);
  let markdown = await response.text();
  markdown = markdown.replace(/^---\\r?\\n[\\s\\S]*?\\r?\\n---\\s*/, '');
  markdown = markdown.replace(/^# .+\\r?\\n(?:\\r?\\n\\*.*\\*\\s*)?/, '');
  const authorButton = (_match, id, label) => `<button class="text-button" data-author="${id}" type="button">${label}</button>`;
  markdown = markdown.replace(/\\[@author:([a-z0-9_-]+)\\|([^\\]]+)\\]/gi, authorButton);
  if (!window.marked?.parse) throw new Error('Не загружен Markdown-рендерер.');
  setArticle02HtmlV050(window.marked.parse(markdown));
}

loadArticle02V050().then(() => new ArchitectureApp()).catch((error) => {
  console.error('Не удалось загрузить статью 1.2, редакцию 0.5.0:', error);
  const content = document.getElementById('content');
  if (content) content.innerHTML = '<section class="startup-error" role="alert"><h1>Не удалось загрузить статью</h1><p>Обновите страницу. Если ошибка повторится, сообщите разработчику.</p></section>';
});
