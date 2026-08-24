import queue
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

sys.path.insert(0, str(Path(__file__).resolve().parent))

import memory_trainer as mt
import locator
import save_utils


TRAINER_DIR = Path(__file__).resolve().parent
GAME_TITLE = '冬日狂想曲'
BG = '#20242e'
PANEL = '#2a3040'
PANEL_LIGHT = '#3d465c'
TEXT = '#e8ebf2'
MUTED = '#b7c0cf'
ACCENT = '#4f9fe8'
TIME_LABELS = ['凌晨', '上午', '下午', '傍晚', '夜晚', '深夜']


class TrainerApp(tk.Tk):
    CHARACTERS = [
        ('结衣', 1, None, 221, 222, 223),
        ('莉音', 2, None, 224, 225, 226),
        ('美雪', 3, None, 227, 228, 229),
        ('灯里', 4, None, 230, 231, 232),
        ('镜', 5, None, 233, 234, 235),
        ('美月', 6, None, 236, 237, 238),
        ('铃', 7, None, 241, 242, 243),
        ('雫', 8, None, 244, 245, 246),
        ('奏惠', 9, None, 247, 248, 249),
        ('光', 10, None, 250, 251, 252),
        ('姑父', None, 13, None, None, None),
    ]

    CUSTOM_IDS = {
        '体力': 438,
        '体力上限': 439,
        '性欲': 436,
        '性欲上限': 437,
        '回忆点': 440,
        '心情值': 134,
        '剩余天数': 140,
        '时间带': 158,
        '当前小时': 239,
        '当前分钟': 240,
        '姑父警戒': 13,
        '结衣好感': 1,
        '莉音好感': 2,
        '美雪好感': 3,
        '灯里好感': 4,
        '镜好感': 5,
        '美月好感': 6,
        '铃好感': 7,
        '雫好感': 8,
        '奏惠好感': 9,
        '光好感': 10,
    }

    def __init__(self):
        super().__init__()
        self.title(f'{GAME_TITLE} 修改器 Demo')
        self.geometry('1120x860')
        self.minsize(960, 720)
        self.configure(bg=BG)

        self.handle = None
        self.base = None
        self.gold_slot = None
        self.msg_queue = queue.Queue()
        self.game_root = save_utils.find_game_root()
        self.item_names = save_utils.load_item_names(self.game_root)
        self.item_follow = True
        self.freezer = mt.Freezer()
        self.freezer.start()

        self._build_style()
        self._set_window_icon()
        self._build_ui()

        self.protocol('WM_DELETE_WINDOW', self.on_close)
        self.after(100, self._poll_queue)
        self.after(1200, self.refresh_values)
        self.after(400, self.connect_game)

    def _build_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use('clam')
        except tk.TclError:
            pass
        style.configure(
            'TButton',
            font=('Microsoft YaHei UI', 11, 'bold'),
            padding=(12, 8),
            background='#3f485e',
            foreground=TEXT,
            borderwidth=0,
        )
        style.map(
            'TButton',
            background=[('active', '#57627c'), ('pressed', '#2e3547')],
            foreground=[('disabled', MUTED)],
        )
        style.configure(
            'Accent.TButton',
            background=ACCENT,
            foreground='#10151d',
            font=('Microsoft YaHei UI', 11, 'bold'),
        )
        style.map(
            'Accent.TButton',
            background=[('active', '#74b9f0'), ('pressed', '#2f78b8')],
        )
        style.configure(
            'TCombobox',
            font=('Microsoft YaHei UI', 11),
            fieldbackground=PANEL_LIGHT,
            background=PANEL_LIGHT,
            foreground=TEXT,
            arrowcolor=TEXT,
            bordercolor=PANEL,
            padding=5,
        )

    def _set_window_icon(self):
        bases = []
        if getattr(sys, 'frozen', False):
            bases.append(Path(sys._MEIPASS))
        bases.append(TRAINER_DIR)
        for base in bases:
            ico = base / 'zuoshangjiao.ico'
            if ico.exists():
                try:
                    self.iconbitmap(str(ico))
                except tk.TclError:
                    pass
                return

    def _panel(self, parent):
        return tk.Frame(parent, bg=PANEL, padx=14, pady=12)

    def _title(self, parent, text):
        tk.Label(
            parent,
            text=text,
            bg=PANEL,
            fg=ACCENT,
            font=('Microsoft YaHei UI', 11, 'bold'),
        ).pack(anchor='w')

    def _build_ui(self):
        header = tk.Frame(self, bg='#171a21', padx=18, pady=12)
        header.pack(fill='x')
        tk.Label(
            header,
            text=f'{GAME_TITLE} 修改器',
            bg='#171a21',
            fg=TEXT,
            font=('Microsoft YaHei UI', 18, 'bold'),
        ).pack(side='left')
        tk.Label(
            header,
            text='Demo 版 · 单机自用，改完即玩',
            bg='#171a21',
            fg=MUTED,
            font=('Microsoft YaHei UI', 11),
        ).pack(side='left', padx=12, pady=(4, 0))

        status = tk.Frame(self, bg=BG, padx=18, pady=10)
        status.pack(fill='x')
        self.game_status = tk.StringVar(value='正在寻找游戏...')
        self.locate_status = tk.StringVar(value='')
        tk.Label(
            status,
            textvariable=self.game_status,
            bg=BG,
            fg=TEXT,
            font=('Microsoft YaHei UI', 11, 'bold'),
        ).pack(side='left')
        tk.Label(
            status,
            textvariable=self.locate_status,
            bg=BG,
            fg=MUTED,
            font=('Microsoft YaHei UI', 11),
        ).pack(side='left', padx=14)
        ttk.Button(
            status,
            text='重新连接',
            command=self.connect_game,
        ).pack(side='right')
        ttk.Button(
            status,
            text='游戏目录',
            command=self.choose_game_root,
        ).pack(side='right', padx=8)

        scroll_wrap = tk.Frame(self, bg=BG)
        scroll_wrap.pack(fill='both', expand=True)
        body = self._build_scrollable(scroll_wrap)
        body.configure(padx=18, pady=6)
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=3)
        body.columnconfigure(2, weight=3)
        body.rowconfigure(0, weight=1)
        body.rowconfigure(1, weight=0)
        body.rowconfigure(2, weight=0)

        left = self._panel(body)
        left.grid(row=0, column=0, sticky='nsew', padx=(0, 8))
        self._title(left, '实时修改')
        self._build_live_rows(left)

        mid = self._panel(body)
        mid.grid(row=0, column=1, sticky='nsew', padx=(8, 8))
        self._title(mid, '人物数值（先选人再看）')
        self._build_actor_panel(mid)

        right = self._panel(body)
        right.grid(row=0, column=2, sticky='nsew', padx=(8, 0))
        self._title(right, '存档修改（重进生效）')
        self._build_save_panel(right)

        custom_panel = self._panel(body)
        custom_panel.grid(
            row=1, column=0, columnspan=3, sticky='ew', pady=(10, 0)
        )
        self._build_custom_panel(custom_panel)

        log_panel = self._panel(body)
        log_panel.grid(
            row=2, column=0, columnspan=3, sticky='ew', pady=(10, 0)
        )
        self._title(log_panel, '最近操作')
        self.log_text = tk.Text(
            log_panel,
            height=4,
            bg='#171a21',
            fg=TEXT,
            insertbackground=TEXT,
            relief='flat',
            font=('Microsoft YaHei UI', 11),
            padx=8,
            pady=6,
        )
        self.log_text.pack(fill='x', pady=(6, 0))
        self.log_text.configure(state='disabled')

    def _build_scrollable(self, parent):
        canvas = tk.Canvas(
            parent,
            bg=BG,
            highlightthickness=0,
            borderwidth=0,
        )
        scrollbar = ttk.Scrollbar(
            parent,
            orient='vertical',
            command=canvas.yview,
        )
        inner = tk.Frame(canvas, bg=BG)
        inner_id = canvas.create_window((0, 0), window=inner, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)

        inner.bind(
            '<Configure>',
            lambda _: canvas.configure(scrollregion=canvas.bbox('all')),
        )
        canvas.bind(
            '<Configure>',
            lambda event: canvas.itemconfigure(inner_id, width=event.width),
        )

        def bind_wheel(_):
            canvas.bind_all('<MouseWheel>', self._on_mousewheel)

        def unbind_wheel(_):
            canvas.unbind_all('<MouseWheel>')

        inner.bind('<Enter>', bind_wheel)
        inner.bind('<Leave>', unbind_wheel)

        scrollbar.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)
        self._scroll_canvas = canvas
        return inner

    def _on_mousewheel(self, event):
        if hasattr(self, '_scroll_canvas'):
            self._scroll_canvas.yview_scroll(
                int(-event.delta / 120),
                'units',
            )

    def _build_live_rows(self, parent):
        self.value_vars = {}
        rows = [
            ('体力', 438, [('回满', 'refill')]),
            ('体力上限', 439, []),
            ('性欲', 436, [('清零', 'lust_clear')]),
            ('回忆点', 440, [('9999', 'memory_boost')]),
            ('心情值', 134, [('9999', 'mood_boost')]),
            ('剩余天数', 140, []),
            ('姑父警戒', 13, [('清零', 'guard_clear')]),
        ]
        for label, var_id, actions in rows:
            row = tk.Frame(parent, bg=PANEL, pady=3)
            row.pack(fill='x', pady=2)
            tk.Label(
                row,
                text=label,
                width=7,
                anchor='w',
                bg=PANEL,
                fg=MUTED,
                font=('Microsoft YaHei UI', 11),
            ).pack(side='left')
            var = tk.StringVar(value='-')
            self.value_vars[var_id] = var
            tk.Label(
                row,
                textvariable=var,
                width=6,
                anchor='w',
                bg=PANEL,
                fg=TEXT,
                font=('Microsoft YaHei UI', 12, 'bold'),
            ).pack(side='left')
            for text, action in actions:
                ttk.Button(
                    row,
                    text=text,
                    command=getattr(self, action),
                ).pack(side='right', padx=3)

        self._build_time_row(parent)

        ttk.Button(
            parent,
            text='全部拉到 9999',
            style='Accent.TButton',
            command=self.mega_boost,
        ).pack(fill='x', pady=(12, 0))
        tk.Label(
            parent,
            text='冬日版没有行动点，时间是按时段流动的；体力、性欲、回忆点这些是核心数值。',
            bg=PANEL,
            fg=MUTED,
            font=('Microsoft YaHei UI', 11),
            justify='left',
            wraplength=310,
        ).pack(anchor='w', pady=(10, 0))

    def _build_time_row(self, parent):
        top = tk.Frame(parent, bg=PANEL, pady=3)
        top.pack(fill='x', pady=2)
        tk.Label(
            top,
            text='时间带',
            width=7,
            anchor='w',
            bg=PANEL,
            fg=MUTED,
            font=('Microsoft YaHei UI', 11),
        ).pack(side='left')
        self.value_vars[158] = tk.StringVar(value='-')
        tk.Label(
            top,
            textvariable=self.value_vars[158],
            width=6,
            anchor='w',
            bg=PANEL,
            fg=TEXT,
            font=('Microsoft YaHei UI', 12, 'bold'),
        ).pack(side='left')
        ttk.Button(
            top,
            text='-1',
            command=self.time_minus,
        ).pack(side='right', padx=3)
        ttk.Button(
            top,
            text='+1',
            command=self.time_plus,
        ).pack(side='right', padx=3)

        bottom = tk.Frame(parent, bg=PANEL, pady=3)
        bottom.pack(fill='x', pady=(0, 2))
        for index, label in enumerate(TIME_LABELS):
            ttk.Button(
                bottom,
                text=label,
                command=lambda v=index: self.time_set(v),
            ).pack(side='left', padx=2, fill='x', expand=True)

        clock = tk.Frame(parent, bg=PANEL, pady=3)
        clock.pack(fill='x', pady=2)
        tk.Label(
            clock,
            text='时刻',
            width=7,
            anchor='w',
            bg=PANEL,
            fg=MUTED,
            font=('Microsoft YaHei UI', 11),
        ).pack(side='left')
        self.clock_var = tk.StringVar(value='-')
        tk.Label(
            clock,
            textvariable=self.clock_var,
            width=6,
            anchor='w',
            bg=PANEL,
            fg=TEXT,
            font=('Microsoft YaHei UI', 12, 'bold'),
        ).pack(side='left')

        edit_clock = tk.Frame(parent, bg=PANEL, pady=3)
        edit_clock.pack(fill='x', pady=2)
        tk.Label(
            edit_clock,
            text='改时刻',
            width=7,
            anchor='w',
            bg=PANEL,
            fg=MUTED,
            font=('Microsoft YaHei UI', 11),
        ).pack(side='left')
        self.hour_var = tk.StringVar(value='8')
        self.hour_entry = tk.Entry(
            edit_clock,
            textvariable=self.hour_var,
            width=4,
            bg='#171a21',
            fg=TEXT,
            insertbackground=TEXT,
            relief='flat',
            font=('Microsoft YaHei UI', 11),
            justify='center',
        )
        self.hour_entry.pack(side='left')
        tk.Label(
            edit_clock,
            text=':',
            bg=PANEL,
            fg=MUTED,
            font=('Microsoft YaHei UI', 11, 'bold'),
        ).pack(side='left', padx=2)
        self.minute_var = tk.StringVar(value='0')
        self.minute_entry = tk.Entry(
            edit_clock,
            textvariable=self.minute_var,
            width=4,
            bg='#171a21',
            fg=TEXT,
            insertbackground=TEXT,
            relief='flat',
            font=('Microsoft YaHei UI', 11),
            justify='center',
        )
        self.minute_entry.pack(side='left')
        self.lock_time_btn = ttk.Button(
            edit_clock,
            text='锁定并写入',
            command=self.lock_time_now,
        )
        self.lock_time_btn.pack(side='right', padx=3)

    def _build_actor_panel(self, parent):
        self.actor_names = [c[0] for c in self.CHARACTERS]
        self.actor_var = tk.StringVar(value=self.actor_names[0])
        ttk.Combobox(
            parent,
            textvariable=self.actor_var,
            values=self.actor_names,
            state='readonly',
            width=12,
        ).pack(fill='x', pady=(8, 8))
        self.actor_var.trace_add('write', lambda *_: self.refresh_actor())

        self.actor_vals = {}
        self.actor_entries = {}
        self.actor_buttons = {}
        fields = [
            ('aff', '好感度'),
            ('stat1', '淫乱'),
            ('stat2', '奉仕'),
            ('stat3', '变态'),
            ('guard', '警戒度'),
        ]
        self.actor_inputs = {
            'aff': tk.StringVar(value='9999'),
            'stat1': tk.StringVar(value='9999'),
            'stat2': tk.StringVar(value='9999'),
            'stat3': tk.StringVar(value='9999'),
            'guard': tk.StringVar(value='0'),
        }
        for key, label in fields:
            row = tk.Frame(parent, bg=PANEL, pady=2)
            row.pack(fill='x', pady=2)
            tk.Label(
                row,
                text=label,
                width=6,
                anchor='w',
                bg=PANEL,
                fg=MUTED,
                font=('Microsoft YaHei UI', 11),
            ).pack(side='left')
            var = tk.StringVar(value='-')
            self.actor_vals[key] = var
            tk.Label(
                row,
                textvariable=var,
                width=6,
                anchor='w',
                bg=PANEL,
                fg=TEXT,
                font=('Microsoft YaHei UI', 13, 'bold'),
            ).pack(side='left')

            entry = tk.Entry(
                row,
                textvariable=self.actor_inputs[key],
                width=7,
                bg='#171a21',
                fg=TEXT,
                insertbackground=TEXT,
                relief='flat',
                font=('Microsoft YaHei UI', 11),
                justify='center',
            )
            entry.pack(side='right', padx=3)
            write_btn = ttk.Button(
                row,
                text='写入',
                command=lambda k=key: self.actor_write(k),
            )
            write_btn.pack(side='right', padx=2)
            boost_label = '清零' if key == 'guard' else '9999'
            boost_btn = ttk.Button(
                row,
                text=boost_label,
                command=lambda k=key: self.actor_boost(k),
            )
            boost_btn.pack(side='right', padx=2)
            self.actor_entries[key] = entry
            self.actor_buttons[key] = [write_btn, boost_btn]

        tk.Label(
            parent,
            text='姑父只有警戒度可改；好感改动太大可能卡剧情锁，建议配合剧情慢慢来。',
            bg=PANEL,
            fg=MUTED,
            font=('Microsoft YaHei UI', 11),
            justify='left',
            wraplength=300,
        ).pack(anchor='w', pady=(10, 0))
        self.update_actor_fields()

    def _actor_ids(self):
        name = self.actor_var.get()
        for item in self.CHARACTERS:
            if item[0] == name:
                return item
        return self.CHARACTERS[0]

    def refresh_actor(self):
        if not self.handle or self.base is None:
            return
        _, aff_id, guard_id, stat1, stat2, stat3 = self._actor_ids()
        values = {
            'aff': locator.read_var(self.handle, self.base, aff_id) if aff_id is not None else None,
            'stat1': locator.read_var(self.handle, self.base, stat1) if stat1 is not None else None,
            'stat2': locator.read_var(self.handle, self.base, stat2) if stat2 is not None else None,
            'stat3': locator.read_var(self.handle, self.base, stat3) if stat3 is not None else None,
            'guard': locator.read_var(self.handle, self.base, guard_id) if guard_id is not None else None,
        }
        for key, var in self.actor_vals.items():
            value = values.get(key)
            var.set(str(value) if value is not None else '-')
        self.update_actor_fields()

    def update_actor_fields(self):
        _, aff_id, guard_id, stat1, stat2, stat3 = self._actor_ids()
        enabled = {
            'aff': aff_id is not None,
            'stat1': stat1 is not None,
            'stat2': stat2 is not None,
            'stat3': stat3 is not None,
            'guard': guard_id is not None,
        }
        for key in self.actor_entries:
            state = 'normal' if enabled.get(key) else 'disabled'
            self.actor_entries[key].configure(state=state)
            for btn in self.actor_buttons[key]:
                btn.configure(state=state)

    def actor_write(self, key):
        if not self._ready():
            return
        _, aff_id, guard_id, stat1, stat2, stat3 = self._actor_ids()
        ids = {
            'aff': aff_id,
            'stat1': stat1,
            'stat2': stat2,
            'stat3': stat3,
            'guard': guard_id,
        }
        var_id = ids[key]
        if var_id is None:
            self._log('当前人物没有这个数值。')
            return
        try:
            value = int(self.actor_inputs[key].get().strip())
        except ValueError:
            self._log('请输入整数。')
            return
        self._write(var_id, value)

    def actor_boost(self, key):
        if not self._ready():
            return
        _, aff_id, guard_id, stat1, stat2, stat3 = self._actor_ids()
        ids = {
            'aff': aff_id,
            'stat1': stat1,
            'stat2': stat2,
            'stat3': stat3,
            'guard': guard_id,
        }
        var_id = ids[key]
        if var_id is None:
            self._log('当前人物没有这个数值。')
            return
        value = 0 if key == 'guard' else 9999
        self._write(var_id, value)

    def _build_save_panel(self, parent):
        tk.Label(
            parent,
            text='SP、真实金钱、回忆点、背包物品改存档最稳。',
            bg=PANEL,
            fg=MUTED,
            font=('Microsoft YaHei UI', 11),
            justify='left',
            wraplength=310,
        ).pack(anchor='w', pady=(4, 8))

        self.slot_var = tk.StringVar(value='1号存档位')
        slot_values = [f'{i}号存档位' for i in range(1, 17)]
        slot_combo = ttk.Combobox(
            parent,
            textvariable=self.slot_var,
            values=slot_values,
            state='readonly',
        )
        slot_combo.pack(fill='x')
        slot_combo.bind('<<ComboboxSelected>>', lambda _: self.refresh_backup_list())

        self._save_entry_row(parent, 'sp', '技能点')
        self._save_entry_row(parent, 'gold', '金币写入')
        self._save_entry_row(parent, 'memory', '回忆点写入')
        tk.Label(
            parent,
            text='金币最多 99999999，别填太大；改完重进游戏读档才显示。',
            bg=PANEL,
            fg=MUTED,
            font=('Microsoft YaHei UI', 11),
            justify='left',
            wraplength=310,
        ).pack(anchor='w', pady=(6, 0))

        tk.Label(
            parent,
            text='备份存档（自己选，不会自动覆盖）',
            bg=PANEL,
            fg=ACCENT,
            font=('Microsoft YaHei UI', 11, 'bold'),
        ).pack(anchor='w', pady=(12, 4))
        backup_row = tk.Frame(parent, bg=PANEL)
        backup_row.pack(fill='x')
        self.backup_combo = ttk.Combobox(
            backup_row,
            state='readonly',
        )
        self.backup_combo.pack(side='left', fill='x', expand=True)
        ttk.Button(
            backup_row,
            text='恢复所选',
            command=self.restore_backup_save,
        ).pack(side='right', padx=(6, 0))
        ttk.Button(
            parent,
            text='备份当前存档',
            command=self.backup_save,
        ).pack(fill='x', pady=(6, 0))
        self.refresh_backup_list()

        tk.Label(
            parent,
            text='背包物品（菜单里选中的会自动跟过来）',
            bg=PANEL,
            fg=MUTED,
            font=('Microsoft YaHei UI', 11),
        ).pack(anchor='w', pady=(10, 4))
        self.item_combo = ttk.Combobox(
            parent,
            state='readonly',
        )
        self._fill_item_combo()
        self.item_combo.pack(fill='x')
        self.item_combo.bind(
            '<<ComboboxSelected>>',
            lambda *_: setattr(self, 'item_follow', False),
        )

        item_row = tk.Frame(parent, bg=PANEL)
        item_row.pack(fill='x', pady=(8, 0))
        self.item_count_var = tk.StringVar(value='99')
        tk.Entry(
            item_row,
            textvariable=self.item_count_var,
            width=8,
            bg='#171a21',
            fg=TEXT,
            insertbackground=TEXT,
            relief='flat',
            font=('Microsoft YaHei UI', 11),
            justify='center',
        ).pack(side='left', fill='x', expand=True)
        ttk.Button(
            item_row,
            text='改数量',
            command=self.edit_item,
        ).pack(side='right', padx=(6, 0))

        ttk.Button(
            parent,
            text='全部物品 99',
            command=lambda: self.edit_save(['item=all:99']),
        ).pack(fill='x', pady=(8, 0))

        ttk.Button(
            parent,
            text='全部拉满（存档）',
            style='Accent.TButton',
            command=self.save_all_max,
        ).pack(fill='x', pady=(8, 0))
        tk.Label(
            parent,
            text='存档修改后重进游戏读档才显示，会自动备份。',
            bg=PANEL,
            fg=MUTED,
            font=('Microsoft YaHei UI', 11),
            justify='left',
            wraplength=310,
        ).pack(anchor='w', pady=(8, 0))

    def _save_entry_row(self, parent, key, button_text):
        row = tk.Frame(parent, bg=PANEL)
        row.pack(fill='x', pady=(8, 0))
        setattr(self, f'custom_{key}_var', tk.StringVar(value='9999'))
        tk.Entry(
            row,
            textvariable=getattr(self, f'custom_{key}_var'),
            width=8,
            bg='#171a21',
            fg=TEXT,
            insertbackground=TEXT,
            relief='flat',
            font=('Microsoft YaHei UI', 11),
            justify='center',
        ).pack(side='left', fill='x', expand=True)
        ttk.Button(
            row,
            text=button_text,
            command=getattr(self, f'custom_{key}'),
        ).pack(side='right', padx=(6, 0))

    def _fill_item_combo(self):
        names = [f'{item_id} {name}' for item_id, name in self.item_names.items()]
        self.item_combo['values'] = names
        if names:
            self.item_combo.set(names[0])

    def _selected_item_id(self):
        text = self.item_combo.get()
        if not text:
            return None
        first = text.split(' ', 1)[0]
        return int(first) if first.isdigit() else None

    def _build_custom_panel(self, parent):
        self._title(parent, '自定义数值（实时生效）')
        row = tk.Frame(parent, bg=PANEL)
        row.pack(fill='x', pady=(8, 0))
        self.custom_id_var = tk.StringVar(value='回忆点')
        ttk.Combobox(
            row,
            textvariable=self.custom_id_var,
            values=list(self.CUSTOM_IDS.keys()),
            state='readonly',
            width=16,
        ).pack(side='left')
        self.custom_value_var = tk.StringVar(value='9999')
        tk.Entry(
            row,
            textvariable=self.custom_value_var,
            width=12,
            bg='#171a21',
            fg=TEXT,
            insertbackground=TEXT,
            relief='flat',
            font=('Microsoft YaHei UI', 11),
            justify='center',
        ).pack(side='left', padx=(8, 0))
        ttk.Button(
            row,
            text='写入',
            command=self.custom_write,
        ).pack(side='left', padx=(8, 0))
        tk.Label(
            parent,
            text='选项目、填任意整数，写入立即生效。',
            bg=PANEL,
            fg=MUTED,
            font=('Microsoft YaHei UI', 11),
        ).pack(anchor='w', pady=(8, 0))

    def _log(self, text):
        self.log_text.configure(state='normal')
        self.log_text.insert('end', text + '\n')
        self.log_text.see('end')
        self.log_text.configure(state='disabled')

    def _poll_queue(self):
        try:
            while True:
                msg = self.msg_queue.get_nowait()
                kind = msg[0]
                if kind == 'connected':
                    _, pid, handle, base, vals, gold_slot = msg
                    self.handle = handle
                    self.base = base
                    self.gold_slot = gold_slot
                    self.game_status.set(f'已连接游戏（PID {pid}）')
                    self.locate_status.set('数值表已识别')
                    self._log('已连接，数值位置识别完成。')
                    self._show_values(vals)
                    self.refresh_actor()
                elif kind == 'log':
                    self._log(msg[1])
                elif kind == 'backups':
                    self.refresh_backup_list()
                elif kind == 'error':
                    self.game_status.set('未连接')
                    self.locate_status.set(msg[1])
                    self._log(msg[1])
        except queue.Empty:
            pass
        self.after(100, self._poll_queue)

    def _show_values(self, vals):
        for var_id, value in vals.items():
            if value is not None and var_id in self.value_vars:
                self.value_vars[var_id].set(str(value))
        self._update_clock(vals)

    def connect_game(self):
        self.game_status.set('正在寻找游戏...')
        self.locate_status.set('')
        threading.Thread(target=self._connect_worker, daemon=True).start()

    def choose_game_root(self):
        path = filedialog.askdirectory(title=f'选择“{GAME_TITLE}”游戏目录')
        if not path:
            return
        root = Path(path)
        if not save_utils._is_game_root(root):
            self._log(f'这个目录不是有效的{GAME_TITLE}游戏目录。')
            return
        self.game_root = root
        self.item_names = save_utils.load_item_names(root)
        self._fill_item_combo()
        self._log(f'游戏目录已设为：{root}')
        self.connect_game()

    def _connect_worker(self):
        try:
            pid = locator.find_game_pid()
            if pid is None:
                self.msg_queue.put(
                    ('error', '没找到游戏，请先打开游戏并进入存档。')
                )
                return
            handle = mt.open_process(pid)
            if not handle:
                self.msg_queue.put(
                    ('error', '读不到游戏内存，请用管理员身份打开本程序。')
                )
                return
            templates = save_utils.load_templates(self.game_root)
            expected = templates.get('length') if templates else None
            candidate = locator.find_best_candidate(
                handle, expected_length=expected, templates=templates
            )
            if candidate is None:
                mt.kernel32.CloseHandle(handle)
                self.msg_queue.put(
                    ('error', '游戏开着，但没能自动识别数值，重进存档后再试一次。')
                )
                return
            base, vals = candidate
            self.msg_queue.put(('connected', pid, handle, base, vals, None))
        except Exception as exc:
            self.msg_queue.put(('error', f'连接出错：{exc}'))

    def _ready(self):
        if not self.handle or self.base is None:
            self._log('还没连上游戏，先点重新连接。')
            return False
        return True

    def _write(self, var_id, value):
        if not self._ready():
            return False
        ok = locator.write_var(self.handle, self.base, var_id, value)
        self._log(f'已写入：{var_id} = {value}' if ok else '写入失败')
        return ok

    def refill(self):
        if not self._ready():
            return
        max_value = locator.read_var(self.handle, self.base, 439)
        target = max_value if isinstance(max_value, (int, float)) and max_value > 0 else 9999
        self._write(438, int(target))

    def lust_clear(self):
        self._write(436, 0)
        self._log('性欲已清零')

    def memory_boost(self):
        self._write(440, 9999)

    def mood_boost(self):
        self._write(134, 9999)

    def guard_clear(self):
        self._write(13, 0)

    def time_plus(self):
        if not self._ready():
            return
        current = locator.read_var(self.handle, self.base, 158)
        value = 0 if current is None or int(current) >= 5 else int(current) + 1
        self._write(158, value)

    def time_minus(self):
        if not self._ready():
            return
        current = locator.read_var(self.handle, self.base, 158)
        value = 5 if current is None or int(current) <= 0 else int(current) - 1
        self._write(158, value)

    def time_set(self, value):
        self._write(158, value)

    def _read_time_input(self):
        if not self._ready():
            return None
        try:
            hour = int(self.hour_var.get().strip())
            minute = int(self.minute_var.get().strip())
        except ValueError:
            self._log('时和分都要填整数。')
            return None
        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            self._log('小时填 0-23，分钟填 0-59。')
            return None
        return hour, minute

    def lock_time_now(self):
        time_value = self._read_time_input()
        if time_value is None:
            return
        hour, minute = time_value
        self._write(239, hour)
        self._write(240, minute)
        hour_addr = self.base + locator.ELEMENT_BASE + 4 * 239
        minute_addr = self.base + locator.ELEMENT_BASE + 4 * 240
        self.freezer.add(self.handle, hour_addr, hour << 1, 'u32')
        self.freezer.add(self.handle, minute_addr, minute << 1, 'u32')
        self.lock_time_btn.configure(text='解锁时刻')
        self.lock_time_btn.configure(command=self.unlock_time)
        self._log(f'时刻已锁定为 {hour:02d}:{minute:02d}')

    def unlock_time(self):
        self.freezer.remove(remove_all=True)
        self.lock_time_btn.configure(text='锁定并写入')
        self.lock_time_btn.configure(command=self.lock_time_now)
        self._log('时刻已解锁，恢复自然流逝。')

    def mega_boost(self):
        edits = [(438, 9999), (439, 9999), (436, 0), (440, 9999), (13, 0)]
        edits += [(i, 9999) for i in range(1, 11)]
        edits += [(i, 9999) for i in range(221, 253)]
        for var_id, value in edits:
            self._write(var_id, value)

    def _custom_target(self):
        var_id = self.CUSTOM_IDS.get(self.custom_id_var.get())
        try:
            value = int(self.custom_value_var.get().strip())
        except ValueError:
            self._log('自定义数值请输入整数。')
            return None
        return var_id, value

    def custom_write(self):
        target = self._custom_target()
        if target:
            self._write(target[0], target[1])

    def custom_sp(self):
        try:
            value = int(self.custom_sp_var.get().strip())
        except ValueError:
            self._log('技能点请输入整数。')
            return
        self.edit_save([f'sp={value}'])

    def custom_gold(self):
        if not self.game_root:
            self._log('还没找到游戏目录，请先点“游戏目录”选择。')
            return
        try:
            value = int(self.custom_gold_var.get().strip())
        except ValueError:
            self._log('金币请输入整数。')
            return
        if value < 0:
            value = 0
        if value > 99999999:
            self._log('金币最多 99999999，已按上限写入。')
            value = 99999999
        self.edit_save([f'gold={value}'])

    def custom_memory(self):
        if not self.game_root:
            self._log('还没找到游戏目录，请先点“游戏目录”选择。')
            return
        try:
            value = int(self.custom_memory_var.get().strip())
        except ValueError:
            self._log('回忆点请输入整数。')
            return
        self.edit_save([f'memory={value}'])

    def _current_slot(self):
        text = self.slot_var.get()
        try:
            return int(text.split('号')[0])
        except (ValueError, IndexError):
            return 1

    def refresh_backup_list(self):
        if not self.game_root:
            self.backup_combo['values'] = []
            return
        names = save_utils.list_backups(self.game_root, self._current_slot())
        self.backup_combo['values'] = names
        if names:
            self.backup_combo.set(names[0])
        else:
            self.backup_combo.set('')

    def backup_save(self):
        if not self.game_root:
            self._log('还没找到游戏目录，请先点“游戏目录”选择。')
            return
        try:
            name = save_utils.create_backup(
                self.game_root,
                self._current_slot(),
            )
            self.refresh_backup_list()
            self._log(f'已手动备份：{name}')
        except Exception as exc:
            self._log(f'备份失败：{exc}')

    def restore_backup_save(self):
        if not self.game_root:
            self._log('还没找到游戏目录，请先点“游戏目录”选择。')
            return
        name = self.backup_combo.get()
        if not name:
            self._log('没有可恢复的备份，先点“备份当前存档”。')
            return
        if not messagebox.askyesno(
            '恢复备份',
            f'确定用 {name} 覆盖当前存档吗？',
        ):
            return
        try:
            path = save_utils.restore_backup(
                self.game_root,
                self._current_slot(),
                name,
            )
            self._log(f'已恢复备份：{path}')
        except Exception as exc:
            self._log(f'恢复失败：{exc}')

    def edit_item(self):
        item_id = self._selected_item_id()
        if item_id is None:
            self._log('请先选择一个物品。')
            return
        try:
            count = int(self.item_count_var.get().strip())
        except ValueError:
            self._log('物品数量请输入整数。')
            return
        self.edit_save([f'item={item_id}:{count}'])

    def save_all_max(self):
        edits = [
            'sp=9999',
            'gold=9999',
            'memory=9999',
            'stamina=9999',
            'max=9999',
            'lust=0',
            'item=all:99',
            '13=0',
        ]
        edits += [f'{i}=9999' for i in range(1, 11)]
        edits += [f'{i}=9999' for i in range(221, 253)]
        self.edit_save(edits)

    def edit_save(self, edits):
        if not self.game_root:
            self._log('还没找到游戏目录，请先点“游戏目录”选择。')
            return
        slot = self._current_slot()
        threading.Thread(
            target=self._save_worker,
            args=(slot, list(edits)),
            daemon=True,
        ).start()

    def _save_worker(self, slot, edits):
        try:
            save_utils.edit_save(self.game_root, slot, edits)
            self.msg_queue.put(
                ('log', '存档已修改，重进游戏读档即可看到（已自动备份）。')
            )
            self.msg_queue.put(('backups',))
        except Exception as exc:
            self.msg_queue.put(('log', f'存档修改出错：{exc}'))

    def _update_clock(self, vals):
        hour = vals.get(239)
        minute = vals.get(240)
        if isinstance(hour, (int, float)) and isinstance(minute, (int, float)):
            self.clock_var.set(f'{int(hour):02d}:{int(minute):02d}')
            focused = self.focus_get()
            if focused not in (self.hour_entry, self.minute_entry):
                self.hour_var.set(str(int(hour)))
                self.minute_var.set(str(int(minute)))
        else:
            self.clock_var.set('-')

    def refresh_values(self):
        if self.handle and self.base is not None:
            vals = {
                var_id: locator.read_var(self.handle, self.base, var_id)
                for var_id in locator.VAR_IDS
            }
            for var_id, value in vals.items():
                if value is not None and var_id in self.value_vars:
                    self.value_vars[var_id].set(str(value))
            self._update_clock(vals)
            self.refresh_actor()
            self._follow_selected_item()
        self.after(1200, self.refresh_values)

    def _follow_selected_item(self):
        if not self.item_follow or not self.item_names:
            return
        item_id = locator.read_var(self.handle, self.base, 115)
        if isinstance(item_id, (int, float)) and int(item_id) > 0:
            item_id = int(item_id)
            name = self.item_names.get(item_id)
            if name:
                self.item_combo.set(f'{item_id} {name}')

    def on_close(self):
        self.freezer.stop()
        if self.handle:
            mt.kernel32.CloseHandle(self.handle)
        self.destroy()


if __name__ == '__main__':
    TrainerApp().mainloop()
