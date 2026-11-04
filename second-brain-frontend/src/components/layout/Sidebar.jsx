import brainLogo from "../../images/2ndbrainlogo.png";

function Sidebar({ page, onChangePage }) {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <img src={brainLogo} alt="" className="sidebar-logo" />
        <h1>Second Brain</h1>
      </div>

      <nav className="sidebar-nav">
        <button
          className={page === "chat" ? "active" : ""}
          onClick={() => onChangePage("chat")}
        >
          Chat
        </button>

        <button
          className={page === "journal" ? "active" : ""}
          onClick={() => onChangePage("journal")}
        >
          Journal
        </button>
      </nav>
    </aside>
  );
}

export default Sidebar;