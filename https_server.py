"""
Secure HTTPS Full-Stack Web Application for Tic-Tac-Toe Pro
Features:
- Pure HTTPS (TLS/SSL) Server on port 8443 (e.g., https://localhost:8443)
- Incorporates Graph Data Structure:
    * 9-node Grid Connectivity Graph & 8 winning 3-cliques
    * BFS Graph Pathfinding for finding shortest winning paths
    * Node degree heuristics
- Incorporates MoveStack (LIFO) for Undo operations
- Incorporates Minimax AI algorithm with difficulty settings
- Modern 3D Tactile Frontend (Neumorphic texture matching reference image)
- Responsive for Mobile and Fullscreen Desktop
- Live REST API over HTTPS for moves, hints, undo, and state transitions
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import ssl
import json
import os
from game_logic import TicTacToeBoard, get_best_move
from generate_ssl import generate_self_signed_cert

board = TicTacToeBoard()
scores = {'X': 0, 'O': 0, 'Ties': 0}
mode = "AI"
ai_difficulty = "Unbeatable (Minimax)"

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Tic-Tac-Toe Pro · HTTPS & Graph DSA Edition</title>
  <style>
    :root {
      --bg-dark: #1A2A33;
      --panel-bg: #192A32;
      --tile-bg: #1F3641;
      --tile-shadow: #10212A;
      --tile-hover: #264453;
      --teal: #31C3BD;
      --teal-shadow: #118C87;
      --orange: #F2B137;
      --orange-shadow: #CC8B13;
      --silver: #A8BFC9;
      --silver-shadow: #718E9B;
      --text-dark: #1A2A33;
      --text-light: #F0F4FC;
      --border: #283C47;
    }

    body.light-theme {
      --bg-dark: #EBF2F7;
      --panel-bg: #FFFFFF;
      --tile-bg: #D6E4ED;
      --tile-shadow: #B0C5D3;
      --tile-hover: #C5D8E4;
      --teal: #009E97;
      --teal-shadow: #006C67;
      --orange: #E68A00;
      --orange-shadow: #B86E00;
      --silver: #7E99A8;
      --silver-shadow: #5D7684;
      --text-dark: #1A2A33;
      --text-light: #1A2A33;
      --border: #D0DEE7;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', system-ui, sans-serif; }
    body {
      background-color: var(--bg-dark);
      color: var(--text-light);
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      transition: background 0.3s;
    }

    /* Top Navigation */
    header {
      background: var(--panel-bg);
      padding: 12px 28px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid var(--border);
    }
    .brand { font-size: 1.3rem; font-weight: 800; color: var(--teal); display: flex; align-items: center; gap: 8px; }
    .secure-badge {
      background: rgba(49, 195, 189, 0.15);
      border: 1px solid var(--teal);
      color: var(--teal);
      padding: 4px 10px;
      border-radius: 20px;
      font-size: 0.75rem;
      font-weight: 700;
      display: flex;
      align-items: center;
      gap: 5px;
    }
    .top-actions { display: flex; align-items: center; gap: 12px; }
    .theme-btn {
      background: var(--tile-bg);
      color: var(--text-light);
      border: none;
      padding: 8px 16px;
      border-radius: 8px;
      font-weight: 700;
      cursor: pointer;
      box-shadow: 0 4px var(--tile-shadow);
      transition: transform 0.1s;
    }
    .theme-btn:active { transform: translateY(3px); box-shadow: 0 1px var(--tile-shadow); }

    /* Dashboard Layout */
    .dashboard {
      flex: 1;
      display: grid;
      grid-template-columns: 320px 480px 1fr;
      gap: 20px;
      padding: 24px;
      max-width: 1600px;
      margin: 0 auto;
      width: 100%;
    }

    .panel {
      background: var(--panel-bg);
      border-radius: 16px;
      padding: 20px;
      border: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      gap: 16px;
    }

    .panel-title {
      font-size: 1rem;
      font-weight: 800;
      color: var(--teal);
      display: flex;
      align-items: center;
      gap: 8px;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }

    /* Game Arena (Center) */
    .game-arena {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      background: transparent;
      border: none;
      padding: 10px;
    }

    .arena-header {
      width: 100%;
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
    }
    .xo-logo { font-size: 2.2rem; font-weight: 900; }
    .xo-logo .x { color: var(--teal); }
    .xo-logo .o { color: var(--orange); }

    .turn-pill {
      background: var(--tile-bg);
      color: var(--silver);
      padding: 10px 24px;
      border-radius: 12px;
      font-weight: 800;
      font-size: 1rem;
      box-shadow: 0 5px var(--tile-shadow);
      letter-spacing: 1px;
    }

    .restart-btn {
      width: 48px;
      height: 48px;
      border-radius: 12px;
      background: var(--silver);
      box-shadow: 0 5px var(--silver-shadow);
      border: none;
      font-size: 1.4rem;
      font-weight: bold;
      color: var(--text-dark);
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: transform 0.1s;
    }
    .restart-btn:active { transform: translateY(4px); box-shadow: 0 1px var(--silver-shadow); }

    /* 3x3 Tactile Grid */
    .grid-board {
      display: grid;
      grid-template-columns: repeat(3, 125px);
      grid-template-rows: repeat(3, 125px);
      gap: 16px;
      margin-bottom: 24px;
    }

    .cell {
      background: var(--tile-bg);
      box-shadow: 0 8px var(--tile-shadow);
      border-radius: 18px;
      border: none;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 3.5rem;
      font-weight: 900;
      transition: transform 0.1s, background 0.2s;
      user-select: none;
    }
    .cell:hover:not(.occupied) {
      background: var(--tile-hover);
    }
    .cell:active:not(.occupied) {
      transform: translateY(6px);
      box-shadow: 0 2px var(--tile-shadow);
    }
    .cell.occupied { cursor: default; }
    .cell.x { color: var(--teal); }
    .cell.o { color: var(--orange); }
    .cell.win-cell {
      background: var(--teal) !important;
      color: var(--text-dark) !important;
      box-shadow: 0 8px var(--teal-shadow) !important;
    }
    .cell.win-cell.o-win {
      background: var(--orange) !important;
      box-shadow: 0 8px var(--orange-shadow) !important;
    }

    /* Score Badges */
    .score-row {
      width: 100%;
      display: grid;
      grid-template-columns: 1fr 1fr 1fr;
      gap: 14px;
    }
    .score-card {
      padding: 12px 14px;
      border-radius: 14px;
      text-align: center;
      color: var(--text-dark);
      display: flex;
      flex-direction: column;
      gap: 2px;
      box-shadow: 0 6px rgba(0,0,0,0.25);
    }
    .score-card.x-card { background: var(--teal); box-shadow: 0 6px var(--teal-shadow); }
    .score-card.tie-card { background: var(--silver); box-shadow: 0 6px var(--silver-shadow); }
    .score-card.o-card { background: var(--orange); box-shadow: 0 6px var(--orange-shadow); }
    .score-card .title { font-size: 0.75rem; font-weight: 800; letter-spacing: 0.5px; }
    .score-card .num { font-size: 1.4rem; font-weight: 900; }

    /* Left & Right Panel Elements */
    .control-group {
      background: var(--tile-bg);
      border-radius: 12px;
      padding: 14px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .control-label { font-size: 0.85rem; font-weight: 700; color: var(--silver); }
    select, button.action-btn {
      width: 100%;
      padding: 10px;
      border-radius: 8px;
      border: none;
      background: var(--panel-bg);
      color: var(--text-light);
      font-weight: 600;
      cursor: pointer;
      box-shadow: 0 4px var(--tile-shadow);
    }
    button.action-btn:active { transform: translateY(3px); box-shadow: 0 1px var(--tile-shadow); }

    /* Graph & Stack List Viewers */
    .telemetry-box {
      flex: 1;
      background: var(--tile-bg);
      border-radius: 12px;
      padding: 12px;
      font-family: 'Consolas', monospace;
      font-size: 0.82rem;
      overflow-y: auto;
      max-height: 280px;
      display: flex;
      flex-direction: column;
      gap: 6px;
      border: 1px solid var(--border);
    }
    .log-item { line-height: 1.4; color: var(--silver); }
    .log-item.important { color: var(--teal); font-weight: bold; }
    .log-item.warning { color: var(--orange); font-weight: bold; }

    .graph-badge {
      display: inline-block;
      padding: 2px 6px;
      background: rgba(49,195,189,0.2);
      border-radius: 4px;
      color: var(--teal);
      font-size: 0.75rem;
      margin-top: 4px;
    }

    @media (max-width: 1100px) {
      .dashboard { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>

  <!-- Top Navigation Header -->
  <header>
    <div class="brand">
      <span>⚡ TIC-TAC-TOE PRO</span>
      <span class="secure-badge">🔒 HTTPS / TLS 1.3 SECURED</span>
    </div>
    <div class="top-actions">
      <button class="theme-btn" id="themeBtn" onclick="toggleTheme()">🌙 Dark Mode</button>
    </div>
  </header>

  <!-- Main Dashboard Grid -->
  <div class="dashboard">

    <!-- Left Panel: Graph Theory & Move Stack -->
    <div class="panel">
      <div class="panel-title">🧠 Graph DSA & AI Engine</div>
      
      <div class="control-group">
        <div class="control-label">Game Mode</div>
        <select id="modeSelect" onchange="changeMode()">
          <option value="AI">🤖 Single Player (vs Minimax AI)</option>
          <option value="2P">👥 Two Players (Pass & Play)</option>
        </select>
      </div>

      <div class="control-group">
        <div class="control-label">AI Strategy (Graph & Minimax)</div>
        <select id="diffSelect" onchange="changeDifficulty()">
          <option value="Unbeatable (Minimax)">Unbeatable (Minimax Tree)</option>
          <option value="Medium (Smart Balanced)">Medium (Smart Balanced)</option>
          <option value="Easy (Random)">Easy (Random)</option>
        </select>
      </div>

      <div class="control-group">
        <div class="control-label">Graph Traversal Insight (BFS)</div>
        <div id="graphInsight" style="font-size: 0.85rem; color: var(--silver);">
          • Nodes: 9 Grid Vertices<br>
          • Edges: 8 Winning 3-Cliques<br>
          • Center node (1,1) degree = 8
        </div>
        <div class="graph-badge" id="bfsBadge">BFS Win Path: Evaluating...</div>
      </div>

      <div class="control-label" style="margin-top: 4px;">DSA Move Stack (LIFO)</div>
      <div class="telemetry-box" id="stackBox">
        <div class="log-item">[Stack Empty - Ready for Move 1]</div>
      </div>
    </div>

    <!-- Center Arena: 3D Tactile Game (Reference Design) -->
    <div class="game-arena">
      <div class="arena-header">
        <div class="xo-logo"><span class="x">X</span><span class="o">O</span></div>
        <div class="turn-pill" id="turnPill">X TURN</div>
        <button class="restart-btn" onclick="restartMatch()" title="Restart Match">↻</button>
      </div>

      <div class="grid-board" id="gridBoard">
        <!-- 9 Tactile Cells Generated via JS -->
      </div>

      <div class="score-row">
        <div class="score-card x-card">
          <div class="title">X (YOU)</div>
          <div class="num" id="scoreX">0</div>
        </div>
        <div class="score-card tie-card">
          <div class="title">TIES</div>
          <div class="num" id="scoreTies">0</div>
        </div>
        <div class="score-card o-card">
          <div class="title" id="oLabel">O (CPU)</div>
          <div class="num" id="scoreO">0</div>
        </div>
      </div>
    </div>

    <!-- Right Panel: Quick Actions & HTTPS Audit Stream -->
    <div class="panel">
      <div class="panel-title">⚡ HTTPS Actions & Audit Log</div>

      <div class="control-group">
        <button class="action-btn" onclick="undoMove()" style="background: var(--tile-bg);">↶ Undo Move (Pop Stack)</button>
        <button class="action-btn" onclick="getGraphHint()" style="background: var(--orange); color: var(--text-dark);">💡 Graph BFS Hint</button>
        <button class="action-btn" onclick="clearScores()" style="background: var(--tile-bg);">🗑️ Clear Scoreboard</button>
      </div>

      <div class="control-label">Live HTTPS Event Stream</div>
      <div class="telemetry-box" id="auditBox">
        <div class="log-item important">[SECURE] Connected over HTTPS (TLS 1.3)</div>
      </div>
    </div>

  </div>

  <script>
    let isDark = true;

    function toggleTheme() {
      isDark = !isDark;
      document.body.classList.toggle('light-theme', !isDark);
      document.getElementById('themeBtn').innerText = isDark ? "🌙 Dark Mode" : "☀️ Light Mode";
      logAudit("THEME", `Switched theme to ${isDark ? 'Dark Mode' : 'Light Mode'}`);
    }

    async function apiRequest(endpoint, payload = null) {
      const options = {
        method: payload ? 'POST' : 'GET',
        headers: { 'Content-Type': 'application/json' }
      };
      if (payload) options.body = JSON.stringify(payload);
      const res = await fetch(endpoint, options);
      return await res.json();
    }

    function renderBoard(state) {
      const grid = document.getElementById('gridBoard');
      grid.innerHTML = '';
      for (let r = 0; r < 3; r++) {
        for (let c = 0; c < 3; c++) {
          const val = state.board[r][c];
          const btn = document.createElement('button');
          btn.className = `cell ${val.toLowerCase()} ${val !== ' ' ? 'occupied' : ''}`;
          btn.innerText = val !== ' ' ? val : '';
          btn.onclick = () => makeMove(r, c);
          btn.id = `cell-${r}-${c}`;
          grid.appendChild(btn);
        }
      }

      // Highlight winning cells
      if (state.win_cells) {
        state.win_cells.forEach(([r, c]) => {
          const cell = document.getElementById(`cell-${r}-${c}`);
          cell.classList.add('win-cell');
          if (state.winner === 'O') cell.classList.add('o-win');
        });
      }

      // Update Turn Pill
      const turnPill = document.getElementById('turnPill');
      if (state.winner) {
        turnPill.innerText = `${state.winner} WINS!`;
      } else if (state.is_draw) {
        turnPill.innerText = `TIED!`;
      } else {
        turnPill.innerText = `${state.current_player} TURN`;
      }

      // Update Scores
      document.getElementById('scoreX').innerText = state.scores.X;
      document.getElementById('scoreTies').innerText = state.scores.Ties;
      document.getElementById('scoreO').innerText = state.scores.O;

      // Update Stack View
      const stackBox = document.getElementById('stackBox');
      stackBox.innerHTML = '';
      if (!state.stack || state.stack.length === 0) {
        stackBox.innerHTML = '<div class="log-item">[Stack Empty - Ready for Move 1]</div>';
      } else {
        state.stack.slice().reverse().forEach((item, idx) => {
          const prefix = idx === 0 ? "▶ [TOP] " : `  [${state.stack.length - idx}]   `;
          const div = document.createElement('div');
          div.className = 'log-item' + (idx === 0 ? ' important' : '');
          div.innerText = `${prefix}P${item.player} -> Cell(${item.row + 1},${item.col + 1})`;
          stackBox.appendChild(div);
        });
      }

      // Update Graph BFS Insight
      if (state.bfs_path && state.bfs_path.length > 0) {
        document.getElementById('bfsBadge').innerText = `BFS Win Path: ${state.bfs_path.length} move(s) via (${state.bfs_path[0].row+1},${state.bfs_path[0].col+1})`;
      } else {
        document.getElementById('bfsBadge').innerText = `BFS Win Path: Calculating...`;
      }
    }

    async function fetchState() {
      const data = await apiRequest('/api/state');
      renderBoard(data);
    }

    async function makeMove(r, c) {
      const data = await apiRequest('/api/move', { row: r, col: c });
      if (data.success) {
        logAudit("MOVE", `Player placed on coordinate (${r+1}, ${c+1})`);
        renderBoard(data.state);
        if (data.state.winner) {
          logAudit("WIN", `Player ${data.state.winner} won the round!`, true);
        } else if (data.state.is_draw) {
          logAudit("TIE", `Match ended in a tie.`, true);
        }
      }
    }

    async function undoMove() {
      const data = await apiRequest('/api/undo', {});
      if (data.success) {
        logAudit("UNDO", `Move stack popped (backtracked state)`);
        renderBoard(data.state);
      }
    }

    async function restartMatch() {
      const data = await apiRequest('/api/restart', {});
      logAudit("RESTART", `Board reset for new match`);
      renderBoard(data.state);
    }

    async function clearScores() {
      const data = await apiRequest('/api/clear-scores', {});
      logAudit("SCORE", `Scores reset to 0`);
      renderBoard(data.state);
    }

    async function changeMode() {
      const mode = document.getElementById('modeSelect').value;
      const data = await apiRequest('/api/mode', { mode });
      document.getElementById('oLabel').innerText = mode === 'AI' ? 'O (CPU)' : 'O (P2)';
      logAudit("MODE", `Switched mode to ${mode}`);
      renderBoard(data.state);
    }

    async function changeDifficulty() {
      const diff = document.getElementById('diffSelect').value;
      await apiRequest('/api/difficulty', { difficulty: diff });
      logAudit("AI_DIFF", `AI difficulty set to: ${diff}`);
    }

    async function getGraphHint() {
      const data = await apiRequest('/api/hint');
      if (data.hint) {
        logAudit("HINT", `Graph BFS & Minimax suggests Cell (${data.hint[0]+1}, ${data.hint[1]+1})`, true);
        const cell = document.getElementById(`cell-${data.hint[0]}-${data.hint[1]}`);
        cell.style.background = 'var(--orange)';
        setTimeout(() => cell.style.background = '', 700);
      }
    }

    function logAudit(tag, msg, important = false) {
      const box = document.getElementById('auditBox');
      const time = new Date().toLocaleTimeString();
      const div = document.createElement('div');
      div.className = 'log-item' + (important ? ' important' : '');
      div.innerText = `[${time}] [${tag}] ${msg}`;
      box.appendChild(div);
      box.scrollTop = box.scrollHeight;
    }

    window.onload = fetchState;
  </script>
</body>
</html>
"""


class TicTacToeHTTPSHandler(BaseHTTPRequestHandler):
    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def _get_current_state(self):
        global board, scores
        winner, win_cells = board.check_winner()
        is_draw = board.is_draw()

        # Compute BFS shortest winning path using Graph Data Structure
        bfs_coord = board.get_bfs_graph_hint(board.current_player)
        bfs_path = [{"row": bfs_coord[0], "col": bfs_coord[1]}] if bfs_coord else []

        stack_items = [{"row": r, "col": c, "player": p} for r, c, p in board.move_stack._stack]

        return {
            "board": board.board,
            "current_player": board.current_player,
            "winner": winner,
            "win_cells": win_cells,
            "is_draw": is_draw,
            "scores": scores,
            "stack": stack_items,
            "bfs_path": bfs_path
        }

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode('utf-8'))
        elif self.path == "/api/state":
            self._send_json(self._get_current_state())
        elif self.path == "/api/hint":
            global board
            p = board.current_player
            # Hybrid Graph BFS & Minimax hint
            hint = board.get_bfs_graph_hint(p)
            if not hint:
                hint = get_best_move(board, p)
            self._send_json({"hint": hint})
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        global board, scores, mode, ai_difficulty
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8')
        payload = json.loads(body) if body else {}

        if self.path == "/api/move":
            r, c = payload.get("row"), payload.get("col")
            if board.is_game_over() or not board.is_valid_move(r, c):
                self._send_json({"success": False, "state": self._get_current_state()})
                return

            board.make_move(r, c)
            w, _ = board.check_winner()
            if w:
                scores[w] += 1
            elif board.is_draw():
                scores['Ties'] += 1

            # Handle AI Turn if AI mode
            if not board.is_game_over() and mode == "AI" and board.current_player == 'O':
                if ai_difficulty == "Easy (Random)":
                    ai_move = random.choice(board.get_available_moves())
                elif ai_difficulty == "Medium (Smart Balanced)":
                    ai_move = get_best_move(board, 'O') if random.random() < 0.6 else random.choice(board.get_available_moves())
                else:
                    ai_move = get_best_move(board, 'O')

                if ai_move:
                    board.make_move(ai_move[0], ai_move[1])
                    w2, _ = board.check_winner()
                    if w2:
                        scores[w2] += 1
                    elif board.is_draw():
                        scores['Ties'] += 1

            self._send_json({"success": True, "state": self._get_current_state()})

        elif self.path == "/api/undo":
            if board.move_count > 0:
                if mode == "AI":
                    board.undo_move()
                    board.undo_move()
                else:
                    board.undo_move()
            self._send_json({"success": True, "state": self._get_current_state()})

        elif self.path == "/api/restart":
            board.reset()
            self._send_json({"success": True, "state": self._get_current_state()})

        elif self.path == "/api/clear-scores":
            scores = {'X': 0, 'O': 0, 'Ties': 0}
            self._send_json({"success": True, "state": self._get_current_state()})

        elif self.path == "/api/mode":
            mode = payload.get("mode", "AI")
            board.reset()
            self._send_json({"success": True, "state": self._get_current_state()})

        elif self.path == "/api/difficulty":
            ai_difficulty = payload.get("difficulty", "Unbeatable (Minimax)")
            self._send_json({"success": True})

        else:
            self.send_response(404)
            self.end_headers()


def run_https_server(port=8443):
    cert_file, key_file = generate_self_signed_cert()
    server_address = ('', port)
    httpd = HTTPServer(server_address, TicTacToeHTTPSHandler)

    # Wrap socket with SSL Context
    ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ssl_context.load_cert_chain(certfile=cert_file, keyfile=key_file)
    httpd.socket = ssl_context.wrap_socket(httpd.socket, server_side=True)

    print("=" * 65)
    print("🔒 SECURE HTTPS SERVER LAUNCHED WITH GRAPH DSA")
    print(f"👉 Open in browser: https://localhost:{port}")
    print("=" * 65)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down HTTPS server.")
        httpd.server_close()


if __name__ == "__main__":
    run_https_server()
