// cmd/chat_ui.go
package main

import (
    "context"
    "encoding/json"
    "fmt"
    "log"
    "os"
    "strings"
    "time"

    tea "github.com/charmbracelet/bubbletea"
    "github.com/charmbracelet/bubbles/progress"
    "github.com/charmbracelet/bubbles/spinner"
    "github.com/charmbracelet/bubbles/textarea"
    "github.com/charmbracelet/bubbles/viewport"
    "github.com/charmbracelet/lipgloss"
    "nhooyr.io/websocket"
)



// WSMessage represents incoming JSON from Python server
type WSMessage struct {
	Stage  string `json:"stage"`
	Output string `json:"output"`
	File   string `json:"file,omitempty"`
	Diff   string `json:"diff,omitempty"`
}

// Model holds UI state
type model struct {
	viewport viewport.Model
	input    textarea.Model
	spinner  spinner.Model
	progress progress.Model
	ws       *websocket.Conn
	ctx      context.Context
	err      error
}

// Styling
var (
	userStyle   = lipgloss.NewStyle().Foreground(lipgloss.Color("#69F0AE"))
	agentStyle  = lipgloss.NewStyle().Foreground(lipgloss.Color("#4285F4"))
	errorStyle  = lipgloss.NewStyle().Foreground(lipgloss.Color("#CF6679"))
	headerStyle = lipgloss.NewStyle().Background(lipgloss.Color("#1A1A1A")).Foreground(lipgloss.Color("#E0E0E0")).Padding(0, 1)
	diffAdd     = lipgloss.NewStyle().Foreground(lipgloss.Color("#69F0AE"))
	diffDel     = lipgloss.NewStyle().Foreground(lipgloss.Color("#CF6679"))
	diffCtx     = lipgloss.NewStyle().Foreground(lipgloss.Color("#FFD54F"))
)

// Init
func (m model) Init() tea.Cmd {
	return tea.Batch(
		spinner.Tick,
	)
}

// Update
func (m model) Update(msg tea.Msg) (tea.Model, tea.Cmd) {
	switch msg := msg.(type) {
	case tea.KeyMsg:
		switch msg.String() {
		case "ctrl+c", "q":
			return m, tea.Quit
		case "enter":
			userInput := strings.TrimSpace(m.input.Value())
			if userInput != "" {
				m.viewport.SetContent(m.viewport.View() + "\n" + userStyle.Render("You: "+userInput))
				sendJSON(m.ctx, m.ws, map[string]string{"prompt": userInput})
				m.input.Reset()
			}
		default:
			var cmd tea.Cmd
			m.input, cmd = m.input.Update(msg)
			return m, cmd
		}

	case tea.WindowSizeMsg:
		m.viewport.Width = msg.Width
		m.viewport.Height = msg.Height - 5
		m.input.SetWidth(msg.Width - 2)

	case WSMessage:
		if msg.Stage == "BuilderDraft" && msg.Diff != "" {
			colored := renderDiff(msg.Diff)
			m.viewport.SetContent(m.viewport.View() +
				fmt.Sprintf("\n%s %s\n%s", agentStyle.Render("[Draft] "+msg.File), msg.Output, colored))
		} else if msg.Stage == "Error" {
			m.viewport.SetContent(m.viewport.View() + "\n" + errorStyle.Render("[Error] "+msg.Output))
		} else {
			m.viewport.SetContent(m.viewport.View() +
				"\n" + agentStyle.Render("["+msg.Stage+"] "+msg.Output))
		}

	case error:
		m.err = msg
		return m, tea.Quit
	}
	return m, nil
}

// View
func (m model) View() string {
	header := headerStyle.Render(" Local Agent (Gemini-style) ")
	return header + "\n\n" + m.viewport.View() + "\n\n" + m.input.View()
}

// Helpers
func sendJSON(ctx context.Context, c *websocket.Conn, data interface{}) {
	b, _ := json.Marshal(data)
	c.Write(ctx, websocket.MessageText, b)
}

func renderDiff(diff string) string {
	lines := strings.Split(diff, "\n")
	var out strings.Builder
	for _, line := range lines {
		if strings.HasPrefix(line, "+") && !strings.HasPrefix(line, "+++") {
			out.WriteString(diffAdd.Render(line) + "\n")
		} else if strings.HasPrefix(line, "-") && !strings.HasPrefix(line, "---") {
			out.WriteString(diffDel.Render(line) + "\n")
		} else if strings.HasPrefix(line, "@@") {
			out.WriteString(diffCtx.Render(line) + "\n")
		} else {
			out.WriteString(line + "\n")
		}
	}
	return out.String()
}

// Program entry
func main() {
	ctx := context.Background()
	c, _, err := websocket.Dial(ctx, "ws://127.0.0.1:8765/ws", nil)
	if err != nil {
		log.Fatal("dial:", err)
	}
	defer c.Close(websocket.StatusInternalError, "closing")

	ta := textarea.New()
	ta.Placeholder = "Type your request..."
	ta.Focus()

	vp := viewport.New(80, 20)
	vp.SetContent("Welcome to Local Agent 🚀\n")

	sp := spinner.New()
	sp.Spinner = spinner.Dot

	pr := progress.New(progress.WithDefaultGradient())

	m := model{
		viewport: vp,
		input:    ta,
		spinner:  sp,
		progress: pr,
		ws:       c,
		ctx:      ctx,
	}

	p := tea.NewProgram(m, tea.WithAltScreen())
	if _, err := p.Run(); err != nil {
		fmt.Println("Error running program:", err)
		os.Exit(1)
	}
}

