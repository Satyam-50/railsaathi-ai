"""One local generic credential for the signed-in Windows user. No file fallback."""
import ctypes as ct
from ctypes import wintypes as win

TARGET = "RailSaathiAI/RailRadar"
GENERIC = 1
LOCAL_MACHINE = 2  # Persist across logons of this user on this computer only.
NOT_FOUND = 1168


class Credential(ct.Structure):
    _fields_ = [
        ("Flags", win.DWORD), ("Type", win.DWORD), ("TargetName", win.LPWSTR),
        ("Comment", win.LPWSTR), ("LastWritten", win.FILETIME),
        ("CredentialBlobSize", win.DWORD), ("CredentialBlob", ct.c_void_p),
        ("Persist", win.DWORD), ("AttributeCount", win.DWORD),
        ("Attributes", ct.c_void_p), ("TargetAlias", win.LPWSTR), ("UserName", win.LPWSTR)
    ]


class WindowsVault:
    def __init__(self):
        self.api = ct.WinDLL("Advapi32.dll", use_last_error=True)
        ptr = ct.POINTER(Credential)
        self.api.CredReadW.argtypes = (win.LPCWSTR, win.DWORD, win.DWORD, ct.POINTER(ptr))
        self.api.CredWriteW.argtypes = (ptr, win.DWORD)
        self.api.CredDeleteW.argtypes = (win.LPCWSTR, win.DWORD, win.DWORD)
        self.api.CredFree.argtypes = (ct.c_void_p,)
        self.api.CredFree.restype = None

    def read(self):
        p = ct.POINTER(Credential)()
        if not self.api.CredReadW(TARGET, GENERIC, 0, ct.byref(p)):
            if ct.get_last_error() == NOT_FOUND:
                return None
            raise ct.WinError(ct.get_last_error())
        item = p.contents
        try:
            if not item.CredentialBlob or not 0 < item.CredentialBlobSize <= 2560:
                raise ValueError("Invalid stored credential")
            return ct.string_at(item.CredentialBlob, item.CredentialBlobSize).decode("utf-16-le")
        finally:
            if item.CredentialBlob:
                ct.memset(item.CredentialBlob, 0, item.CredentialBlobSize)
            self.api.CredFree(p)

    def save(self, token):
        data = ct.create_string_buffer(token.encode("utf-16-le"))
        try:
            item = Credential(Type=GENERIC, TargetName=TARGET, UserName="RailRadar",
                              Persist=LOCAL_MACHINE, CredentialBlobSize=len(data)-1,
                              CredentialBlob=ct.addressof(data))
            if not self.api.CredWriteW(ct.byref(item), 0):
                raise ct.WinError(ct.get_last_error())
        finally:
            ct.memset(data, 0, len(data))

    def forget(self):
        if not self.api.CredDeleteW(TARGET, GENERIC, 0) and ct.get_last_error() != NOT_FOUND:
            raise ct.WinError(ct.get_last_error())
