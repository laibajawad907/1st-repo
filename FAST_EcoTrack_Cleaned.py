            if not collector_var.get():
                messagebox.showwarning("Select collector", "Choose a collector first.")
                return
            cid = collector_var.get().split(" — ")[0]
            collector = next((c for c in self.system.collectors if c.collector_id == cid), None)
            try:
                request.assign_collector(collector)
                self._save()
                refresh_rows()
            except ValueError as error:
                messagebox.showwarning("Cannot assign", str(error))

        def collect():
            request = selected_request()
            if request is None: return
            try:
                request.mark_collected()
                self._save()
                refresh_rows()
                messagebox.showinfo("Waste collected",
                                    f"Resident earned {request.get_points()} points.\n"
                                    f"Collector task count has been updated.")
            except ValueError as error:
                messagebox.showwarning("Action not allowed", str(error))

        def recycle():
            request = selected_request()
            if request is None: return
            try:
                request.mark_recycled()
                self._save()
                refresh_rows()
                messagebox.showinfo("Recycling updated", f"Request #{request.request_id} marked Recycled.")
            except ValueError as error:
                messagebox.showwarning("Action not allowed", str(error))

        buttons = tk.Frame(self.content, bg=BG)
        buttons.pack(fill="x", padx=30, pady=(0, 22))
        self._button(buttons, "Assign Collector", assign).pack(side="left", padx=(0, 8))
        self._button(buttons, "Mark Collected", collect, True).pack(side="left", padx=8)
        self._button(buttons, "Mark Recycled", recycle).pack(side="left", padx=8)
        self._button(buttons, "Refresh", lambda: self._refresh_current(self.show_requests), True).pack(side="right")

    def show_analytics(self):
        self._clear()
        self._header("Analytics & Reports", "A summary of EcoTrack activity based on the current saved records.")
        stats = self.system.calculate_statistics()
        card = self._card(self.content)
        card.pack(fill="both", expand=True, padx=30, pady=(0, 15))
        lines = [
            ("Registered residents", stats["residents"]),
            ("Registered collectors", stats["collectors"]),
            ("Total waste items", stats["waste_items"]),
            ("Total reported waste weight", f'{stats["weight"]:.2f} kg'),
            ("Total recycling requests", stats["requests"]),
            ("Pending requests", stats["pending"]),
            ("Collected requests", stats["collected"]),
            ("Recycled requests", stats["recycled"]),
            ("Points awarded", stats["points"]),
            ("Request recycling completion", f'{stats["recycling_rate"]}%'),
        ]
        for i, (label, value) in enumerate(lines):
            line = tk.Frame(card, bg=CARD)
            line.pack(fill="x", padx=25, pady=7)
            tk.Label(line, text=label, bg=CARD, fg=TEXT,
                     font=("Segoe UI", 10)).pack(side="left")
            tk.Label(line, text=str(value), bg=CARD, fg=GREEN,
                     font=("Segoe UI", 10, "bold")).pack(side="right")
            if i != len(lines) - 1:
                tk.Frame(card, bg=BORDER, height=1).pack(fill="x", padx=25, pady=2)

        tk.Label(card, text="WASTE CATEGORY BREAKDOWN", bg=CARD, fg=DARK_GREEN,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=25, pady=(20, 8))
        if stats["categories"]:
            for category, count in stats["categories"].items():
                tk.Label(card, text=f"•  {category}: {count} item(s)", bg=CARD,
                         fg=TEXT, font=("Segoe UI", 10)).pack(anchor="w", padx=30, pady=3)
        else:
            tk.Label(card, text="No waste has been reported yet.", bg=CARD,
                     fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", padx=30, pady=3)

        actions = tk.Frame(self.content, bg=BG)
        actions.pack(fill="x", padx=30, pady=(0, 22))
        self._button(actions, "Save Data", lambda: self._save(quiet=False)).pack(side="left", padx=(0, 8))
        self._button(actions, "Export Report", self.export_report, True).pack(side="left", padx=8)

    def export_report(self):
        stats = self.system.calculate_statistics()
        default_name = f"EcoTrack_Report_{datetime.date.today().isoformat()}.txt"
        path = filedialog.asksaveasfilename(
            title="Export EcoTrack report", defaultextension=".txt",
            initialfile=default_name, filetypes=[("Text files", "*.txt")])
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as file:
                file.write("FAST EcoTrack - Recycling Report\n")
                file.write("=" * 38 + "\n")
                file.write(f"Generated: {datetime.datetime.now():%Y-%m-%d %H:%M}\n\n")
                for key, value in stats.items():
                    file.write(f"{key}: {value}\n")
            messagebox.showinfo("Report exported", f"Report saved to:\n{path}")
        except OSError as error:
            messagebox.showerror("Export error", str(error))

    def on_close(self):
        self._save()
        self.destroy()


if __name__ == "__main__":
    app = EcoTrackGUI()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()
