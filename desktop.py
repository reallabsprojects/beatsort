"""Native desktop window. QtWebEngine is distributed with the application."""
import base64, json, os, threading, sys
from pathlib import Path
from PySide6.QtCore import QObject, Signal, Slot, QTimer, Qt, QUrl
from PySide6.QtGui import QIcon, QKeySequence, QShortcut
from PySide6.QtWidgets import QApplication, QMainWindow, QFileDialog, QMessageBox
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile, QWebEngineScript
import media

def kalameh_script():
    # Public source edition never reads or embeds font binaries. Use installed system fonts.
    return None

class FolderPicker(QObject):
    request=Signal(object)
    def __init__(self,window):
        super().__init__(window);self.window=window;self.request.connect(self.choose)
    @Slot(object)
    def choose(self,job):
        try:
            if job.get('file'):
                job['path']=QFileDialog.getOpenFileName(self.window,'BeatSort | Select audio file','','Audio (*.mp3 *.wav *.flac *.aac *.aiff *.aif *.m4a *.ogg *.opus)')[0]
            else:
                job['path']=QFileDialog.getExistingDirectory(self.window,'BeatSort — انتخاب پوشهٔ موسیقی / Select folder')
        finally:job['done'].set()
    def pick(self, file=False):
        job={'done':threading.Event(),'path':'','file':file};self.request.emit(job)
        if not job['done'].wait(300):raise RuntimeError('Folder picker timed out')
        return job['path']

def native_window_script():
    script=QWebEngineScript()
    script.setName('BeatSort native window controls')
    script.setInjectionPoint(QWebEngineScript.InjectionPoint.DocumentReady)
    script.setWorldId(QWebEngineScript.ScriptWorldId.ApplicationWorld)
    script.setRunsOnSubFrames(False)
    script.setSourceCode('''(() => {
        const run=()=>{
            if(document.querySelector('.bs-native-window-controls'))return;
            const group=document.createElement('nav');
            group.className='bs-native-window-controls';
            const buttons=[
                ['minimize','–','کوچک‌کردن پنجره','Minimize window'],
                ['fullscreen','⛶','تغییر حالت تمام‌صفحه (F11)','Toggle fullscreen (F11)'],
                ['close','×','بستن بیت‌سورت','Close BeatSort']
            ];
            for(const [cmd,symbol] of buttons){
                const a=document.createElement('a');
                a.textContent=symbol;a.href='/__native_window/'+cmd;a.dataset.action=cmd;
                group.append(a);
            }
            const localize=()=>{
                const fa=document.documentElement.dir==='rtl';
                group.setAttribute('aria-label',fa?'کنترل پنجره':'Window controls');
                for(const [i,a] of Array.from(group.children).entries()){
                    a.title=buttons[i][fa?2:3];a.setAttribute('aria-label',a.title);
                }
            };
            const header=document.querySelector('header');
            if(header)header.append(group);
            else {group.classList.add('bs-native-window-fallback');document.body.append(group);}
            localize();
            new MutationObserver(localize).observe(document.documentElement,{attributes:true,attributeFilter:['dir']});
        };
        setTimeout(run,0);
    })()''')
    return script

def create_window():
    win=QMainWindow()
    win.setWindowFlag(Qt.WindowType.FramelessWindowHint,True)
    win.setWindowTitle('BeatSort · 0.5.0-rc.5+source.1')
    win.resize(1440,900)
    win.setMinimumSize(900,650)
    return win

def toggle_fullscreen(win):
    if win.isFullScreen():win.showMaximized()
    else:win.showFullScreen()

class LocalPage(QWebEnginePage):
    def __init__(self,profile,origin,parent,window=None):
        super().__init__(profile,parent);self.origin=origin;self.window=window
    def _local(self,url):
        return url.scheme()=='http' and url.host()=='127.0.0.1' and url.port()==self.origin and not url.userInfo()
    def acceptNavigationRequest(self,url,kind,isMainFrame):
        if not self._local(url):return False
        path=url.path()
        if path.startswith('/__native_window/'):
            if self.window is not None and isMainFrame and kind==self.NavigationType.NavigationTypeLinkClicked and self._local(self.url()) and not url.hasQuery() and not url.hasFragment():
                op=path.rsplit('/',1)[1]
                handlers={'close':self.window.close,'minimize':self.window.showMinimized,'fullscreen':lambda:toggle_fullscreen(self.window)}
                if path.count('/')==2 and op in handlers:QTimer.singleShot(0,handlers[op])
            return False
        return True

def launch(db,port=0):
    from app import server
    q=QApplication(sys.argv[:1]);q.setApplicationName('BeatSort')
    try:media.tool('ffmpeg');media.tool('ffprobe')
    except RuntimeError as e:QMessageBox.critical(None,'آماده‌سازی BeatSort',str(e));return 1
    win=create_window()
    picker=FolderPicker(win);s,_=server(db,port,pick_folder=picker.pick,pick_file=lambda:picker.pick(True));worker=threading.Thread(target=s.serve_forever,daemon=True);worker.start()
    view=QWebEngineView(win);profile=QWebEngineProfile('BeatSort050Source1',view);page=LocalPage(profile,s.server_port,view,win);view.setPage(page);win.setCentralWidget(view)
    def save_download(item):
        path,_=QFileDialog.getSaveFileName(win,'خروجی کتابخانهٔ BeatSort / Export',str(Path.home()/item.downloadFileName()))
        if not path:item.cancel();return
        dest=Path(path);item.setDownloadDirectory(str(dest.parent));item.setDownloadFileName(dest.name);item.accept()
    page.scripts().insert(native_window_script())
    font_script=kalameh_script()
    if font_script is not None:page.scripts().insert(font_script)
    full=QShortcut(QKeySequence('F11'),win)
    full.activated.connect(lambda:toggle_fullscreen(win))
    profile.downloadRequested.connect(save_download);view.setUrl(QUrl(s.launch_url));win.showFullScreen()
    try:return q.exec()
    finally:
        view.stop();s.shutdown();s.server_close();worker.join(timeout=3)
        try:s.audio_cache.cleanup()
        except OSError:pass
