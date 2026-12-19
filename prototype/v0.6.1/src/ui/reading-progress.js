import { books, chapterArticles } from '../data/content.js';

const STORAGE_KEY = 'hla-reading-history-v1';
const READABLE_ARTICLE_IDS = new Set(chapterArticles.filter((article) => !article.status.includes('В разработке')).map((article) => article.id));

const emptyState = () => ({
  version: 1,
  lastLocation: null,
  articles: {},
  chapters: {},
  books: {},
});

const now = () => new Date().toISOString();
const clampPercent = (value) => Math.max(0, Math.min(100, Math.round(Number(value) || 0)));
const chapterKey = (bookId, chapterIndex) => `${bookId}:${chapterIndex}`;
const articleRecordKey = (articleId, version) => articleId === '01-02' && version ? `${articleId}@${version}` : articleId;

function readRecord(collection, key) {
  return collection[key] ?? null;
}

function startRecord(collection, key, timestamp) {
  const previous = readRecord(collection, key);
  collection[key] = {
    ...(previous ?? {}),
    started: true,
    startedAt: previous?.startedAt ?? timestamp,
    lastReadAt: timestamp,
    progress: clampPercent(previous?.progress),
    scrollRatio: Math.max(0, Math.min(1, Number(previous?.scrollRatio) || 0)),
  };
  return collection[key];
}

export class ReadingProgress {
  constructor() {
    this.state = this.load();
  }

  load() {
    try {
      const saved = JSON.parse(window.localStorage.getItem(STORAGE_KEY) || 'null');
      if (!saved || saved.version !== 1) return emptyState();
      return {
        ...emptyState(),
        ...saved,
        articles: (() => { const articles = saved.articles && typeof saved.articles === 'object' ? { ...saved.articles } : {}; if (articles['01-02'] && !articles['01-02@0.2.0']) articles['01-02@0.2.0'] = articles['01-02']; delete articles['01-02']; return articles; })(),
        chapters: saved.chapters && typeof saved.chapters === 'object' ? saved.chapters : {},
        books: saved.books && typeof saved.books === 'object' ? saved.books : {},
      };
    } catch {
      return emptyState();
    }
  }

  persist() {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(this.state));
      return true;
    } catch {
      return false;
    }
  }

  markStarted(location) {
    if (!location?.bookId || !['book', 'chapter', 'article'].includes(location.page)) return;
    const timestamp = now();
    const book = startRecord(this.state.books, location.bookId, timestamp);
    if (location.page === 'chapter' || location.page === 'article') {
      startRecord(this.state.chapters, chapterKey(location.bookId, location.chapterIndex ?? 0), timestamp);
    }
    if (location.page === 'article' && location.articleId) {
      startRecord(this.state.articles, articleRecordKey(location.articleId, location.version), timestamp);
    }
    this.state.lastLocation = {
      ...location,
      scrollRatio: this.getScrollRatio(location),
      updatedAt: timestamp,
    };
    book.lastReadAt = timestamp;
    this.updateAggregates();
    this.persist();
  }

  savePosition(location, { scrollRatio = 0, scrollY = 0, progress = null } = {}) {
    if (!location?.bookId || !['book', 'chapter', 'article'].includes(location.page)) return;
    const timestamp = now();
    const ratio = Math.max(0, Math.min(1, Number(scrollRatio) || 0));
    const key = location.page === 'article'
      ? articleRecordKey(location.articleId, location.version)
      : location.page === 'chapter'
        ? chapterKey(location.bookId, location.chapterIndex ?? 0)
        : location.bookId;
    const collection = location.page === 'article'
      ? this.state.articles
      : location.page === 'chapter'
        ? this.state.chapters
        : this.state.books;
    const record = startRecord(collection, key, timestamp);
    record.scrollRatio = ratio;
    record.scrollY = Math.max(0, Math.round(Number(scrollY) || 0));
    record.lastReadAt = timestamp;
    if (location.page === 'article' && progress !== null) {
      record.progress = Math.max(clampPercent(record.progress), clampPercent(progress));
      if (record.progress >= 90) {
        record.progress = 100;
        record.completedAt = record.completedAt ?? timestamp;
      }
    }
    this.state.lastLocation = { ...location, scrollRatio: ratio, updatedAt: timestamp };
    this.updateAggregates();
    this.persist();
  }

  updateAggregates() {
    const chapterCount = (bookId) => {
      const book = books.find((item) => item.id === bookId);
      return Math.max(1, Number(book?.chapters) || 1);
    };
    for (const [key, record] of Object.entries(this.state.chapters)) {
      const separator = key.indexOf(':');
      const bookId = key.slice(0, separator);
      const chapterIndex = Number(key.slice(separator + 1));
      const articles = chapterArticles.filter((article) => {
        if (!READABLE_ARTICLE_IDS.has(article.id)) return false;
        const [articleBook, articleNumber] = article.id.split('-');
        return articleBook === bookId && Math.floor((Number(articleNumber) - 1) / 4) === chapterIndex;
      });
      if (articles.length) {
        record.progress = Math.round(articles.reduce((sum, article) => (
          sum + clampPercent(this.state.articles[articleRecordKey(article.id, article.id === '01-02' ? '0.3.0' : null)]?.progress)
        ), 0) / articles.length);
      }
    }
    for (const [bookId, record] of Object.entries(this.state.books)) {
      const total = chapterCount(bookId);
      let sum = 0;
      for (let index = 0; index < total; index += 1) {
        sum += clampPercent(this.state.chapters[chapterKey(bookId, index)]?.progress);
      }
      record.progress = Math.round(sum / total);
    }
  }

  getScrollRatio(location) {
    if (!location) return 0;
    const record = location.page === 'article'
      ? this.state.articles[articleRecordKey(location.articleId, location.version)]
      : location.page === 'chapter'
        ? this.state.chapters[chapterKey(location.bookId, location.chapterIndex ?? 0)]
        : this.state.books[location.bookId];
    return Math.max(0, Math.min(1, Number(record?.scrollRatio) || 0));
  }

  getSnapshot() {
    this.updateAggregates();
    return {
      lastLocation: this.state.lastLocation,
      articles: { ...this.state.articles },
      chapters: { ...this.state.chapters },
      books: { ...this.state.books },
    };
  }

  getLastLocation() {
    return this.state.lastLocation ? { ...this.state.lastLocation } : null;
  }
}
