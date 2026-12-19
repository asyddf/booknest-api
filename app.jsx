// Если клиент открыт на другом порту (5500), запросы идут на адрес API
const API = window.location.port === "5500" ? "http://127.0.0.1:8000" : "";

function App() {
  const [token, setToken] = React.useState(localStorage.getItem("token") || "");
  const [user, setUser] = React.useState(null);
  const [books, setBooks] = React.useState([]);
  const [authors, setAuthors] = React.useState([]);
  const [wishlist, setWishlist] = React.useState([]);
  const [search, setSearch] = React.useState("");
  const [message, setMessage] = React.useState("");
  const [isError, setIsError] = React.useState(false);

  function showMessage(text, error) {
    setMessage(text);
    setIsError(Boolean(error));
  }

  // Общая функция запросов: добавляет токен и разбирает ошибки
  async function request(path, options) {
    const headers = Object.assign({}, options && options.headers);
    if (token) {
      headers["Authorization"] = "Bearer " + token;
    }
    const response = await fetch(API + path, Object.assign({}, options, { headers: headers }));
    if (response.status === 204) {
      return null;
    }
    const data = await response.json();
    if (!response.ok) {
      throw new Error(typeof data.detail === "string" ? data.detail : "Ошибка в данных запроса");
    }
    return data;
  }

  async function loadBooks() {
    try {
      const data = await request("/books?limit=100&q=" + encodeURIComponent(search));
      setBooks(data);
    } catch (e) {
      showMessage(e.message, true);
    }
  }

  async function loadWishlist() {
    if (!token) {
      setWishlist([]);
      return;
    }
    try {
      setWishlist(await request("/me/wishlist"));
    } catch (e) {
      showMessage(e.message, true);
    }
  }

  async function loadUser() {
    if (!token) {
      setUser(null);
      return;
    }
    try {
      setUser(await request("/auth/me"));
    } catch (e) {
      // токен устарел или неверный
      logout();
    }
  }

  React.useEffect(function () {
    request("/authors?limit=100").then(setAuthors).catch(function () {});
  }, []);

  React.useEffect(function () {
    loadBooks();
  }, [search]);

  React.useEffect(function () {
    loadUser();
    loadWishlist();
  }, [token]);

  async function login(username, password) {
    try {
      const body = new URLSearchParams({ username: username, password: password });
      const data = await request("/auth/login", { method: "POST", body: body });
      localStorage.setItem("token", data.access_token);
      setToken(data.access_token);
      showMessage("Вход выполнен", false);
    } catch (e) {
      showMessage(e.message, true);
    }
  }

  async function register(username, password) {
    try {
      await request("/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: username, password: password }),
      });
      await login(username, password);
      showMessage("Регистрация выполнена, вход выполнен", false);
    } catch (e) {
      showMessage(e.message, true);
    }
  }

  function logout() {
    localStorage.removeItem("token");
    setToken("");
    setUser(null);
    setWishlist([]);
  }

  async function addBook(book) {
    try {
      await request("/books", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(book),
      });
      showMessage("Книга добавлена", false);
      loadBooks();
    } catch (e) {
      showMessage(e.message, true);
    }
  }

  async function deleteBook(id) {
    try {
      await request("/books/" + id, { method: "DELETE" });
      showMessage("Книга удалена", false);
      loadBooks();
      loadWishlist();
    } catch (e) {
      showMessage(e.message, true);
    }
  }

  async function addToWishlist(id) {
    try {
      await request("/me/wishlist/" + id, { method: "POST" });
      showMessage("Добавлено в список желаемого", false);
      loadWishlist();
    } catch (e) {
      showMessage(e.message, true);
    }
  }

  async function removeFromWishlist(id) {
    try {
      await request("/me/wishlist/" + id, { method: "DELETE" });
      loadWishlist();
    } catch (e) {
      showMessage(e.message, true);
    }
  }

  const isLibrarian = user && user.role === "librarian";

  return (
    <div className="page">
      <h1>BookNest</h1>
      <p className="muted">Учебный клиент на React для API книжного клуба</p>

      {message && <div className={isError ? "message error" : "message"}>{message}</div>}

      <div className="card">
        {user ? (
          <div className="row">
            <span>Вы вошли как <b>{user.username}</b> (роль {user.role})</span>
            <button className="light" onClick={logout}>Выйти</button>
          </div>
        ) : (
          <LoginForm onLogin={login} onRegister={register} />
        )}
      </div>

      <div className="card">
        <div className="row">
          <input
            placeholder="Поиск по названию"
            value={search}
            onChange={function (e) { setSearch(e.target.value); }}
          />
          <span className="muted">Найдено книг: {books.length}</span>
        </div>
        {books.map(function (book) {
          return (
            <div className="book" key={book.id}>
              <div>
                <b>{book.title}</b>
                <div className="muted">
                  {book.genre}, {book.year}, рейтинг {book.rating}, {book.available ? "доступна" : "на руках"}
                </div>
              </div>
              <div className="row">
                {user && <button onClick={function () { addToWishlist(book.id); }}>Хочу прочитать</button>}
                {isLibrarian && <button className="danger" onClick={function () { deleteBook(book.id); }}>Удалить</button>}
              </div>
            </div>
          );
        })}
        {books.length === 0 && <p className="muted">Ничего не найдено</p>}
      </div>

      {isLibrarian && <AddBookForm authors={authors} onAdd={addBook} />}

      {user && (
        <div className="card">
          <h3>Мой список желаемого</h3>
          {wishlist.map(function (book) {
            return (
              <div className="book" key={book.id}>
                <span>{book.title}</span>
                <button className="light" onClick={function () { removeFromWishlist(book.id); }}>Убрать</button>
              </div>
            );
          })}
          {wishlist.length === 0 && <p className="muted">Список пуст</p>}
        </div>
      )}
    </div>
  );
}

function LoginForm(props) {
  const [username, setUsername] = React.useState("");
  const [password, setPassword] = React.useState("");

  function submit(e) {
    e.preventDefault();
    props.onLogin(username, password);
  }

  return (
    <form className="row" onSubmit={submit}>
      <input placeholder="Имя" value={username} onChange={function (e) { setUsername(e.target.value); }} />
      <input type="password" placeholder="Пароль" value={password} onChange={function (e) { setPassword(e.target.value); }} />
      <button type="submit">Войти</button>
      <button type="button" className="light" onClick={function () { props.onRegister(username, password); }}>Зарегистрироваться</button>
    </form>
  );
}

function AddBookForm(props) {
  const [title, setTitle] = React.useState("");
  const [authorId, setAuthorId] = React.useState("1");
  const [year, setYear] = React.useState("2000");
  const [genre, setGenre] = React.useState("роман");
  const [rating, setRating] = React.useState("4");

  function submit(e) {
    e.preventDefault();
    props.onAdd({
      title: title,
      author_id: Number(authorId),
      year: Number(year),
      genre: genre,
      rating: Number(rating),
    });
    setTitle("");
  }

  return (
    <div className="card">
      <h3>Добавить книгу (только библиотекарь)</h3>
      <form className="row" onSubmit={submit}>
        <input placeholder="Название" value={title} onChange={function (e) { setTitle(e.target.value); }} />
        <select value={authorId} onChange={function (e) { setAuthorId(e.target.value); }}>
          {props.authors.map(function (a) {
            return <option key={a.id} value={a.id}>{a.name}</option>;
          })}
        </select>
        <input type="number" placeholder="Год" value={year} onChange={function (e) { setYear(e.target.value); }} />
        <input placeholder="Жанр" value={genre} onChange={function (e) { setGenre(e.target.value); }} />
        <input type="number" step="0.1" min="0" max="5" placeholder="Рейтинг" value={rating} onChange={function (e) { setRating(e.target.value); }} />
        <button type="submit">Добавить</button>
      </form>
    </div>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(<App />);
