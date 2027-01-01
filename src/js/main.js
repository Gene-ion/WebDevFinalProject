const api = axios.create({ baseURL: "/api" });

// send the login token with every request
api.interceptors.request.use(config => {
  const token = localStorage.getItem("token");
  if (token) config.headers.Authorization = "Bearer " + token;
  return config;
});

const $ = id => document.getElementById(id);
const goLogin = () => location.href = "/pages/login.html";

function showError(error) {
  if (error.response?.status === 401 && !$("loginForm")) return goLogin();
  const detail = error.response?.data?.detail;
  alert(typeof detail === "string" ? detail : "Something went wrong. Check your input.");
}

const account = () => ({ username: $("username").value.trim(), password: $("password").value });

$("signupForm")?.addEventListener("submit", async e => {
  e.preventDefault();
  try { await api.post("/signup", account()); goLogin(); }
  catch (error) { showError(error); }
});

$("loginForm")?.addEventListener("submit", async e => {
  e.preventDefault();
  try {
    const res = await api.post("/login", account());
    localStorage.setItem("token", res.data.token);
    location.href = "/pages/feed.html";
  } catch (error) { showError(error); }
});

async function run(action) {
  try { await action(); await loadPosts(); }
  catch (error) { showError(error); }
}

function addButton(box, label, onClick) {
  const button = document.createElement("button");
  button.textContent = label;
  button.onclick = onClick;
  box.appendChild(button);
}

async function loadPosts() {
  try {
    const res = await api.get("/posts");
    $("feed").textContent = "";
    for (const post of res.data) {
      const box = document.createElement("div");
      box.className = "post";
      const name = document.createElement("b");
      name.textContent = post.username;
      const text = document.createElement("p");
      text.textContent = post.content;  // textContent blocks injected HTML
      box.append(name, text);
      if (post.mine) {
        addButton(box, "Edit", () => {
          const content = prompt("Edit your post", post.content);
          if (content) run(() => api.put("/posts/" + post.id, { content }));
        });
        addButton(box, "Delete", () => run(() => api.delete("/posts/" + post.id)));
      }
      $("feed").appendChild(box);
    }
  } catch (error) { showError(error); }
}

$("postForm")?.addEventListener("submit", e => {
  e.preventDefault();
  run(async () => {
    await api.post("/posts", { content: $("content").value });
    $("content").value = "";
  });
});

if ($("feed")) loadPosts();

if ($("name")) {
  api.get("/me").then(res => $("name").textContent = "Logged in as " + res.data.username).catch(showError);
  $("logout").onclick = () => { localStorage.removeItem("token"); goLogin(); };
}
