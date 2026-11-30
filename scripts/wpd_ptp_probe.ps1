<#
.SYNOPSIS
Strictly read-only Windows Portable Devices (WPD / WpdMtp) inspector for Stage 3 PTP/MTP reconnaissance.
Queries device properties, capabilities, supported WPD/MTP commands, vendor opcodes advertised in DeviceInfo,
and (with -ReadDeviceInfo) standard ISO 15740 GetDeviceInfo (0x1001) only. Never sends vendor opcodes or writes files.
#>
param(
    [string]$VidFilter = "054C",
    [string]$Out = "",
    [switch]$ReadDeviceInfo,
    [switch]$AllowDefaultOpen,
    [switch]$SelfTest
)

$ErrorActionPreference = "Stop"

Add-Type -TypeDefinition @"
using System;
using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;

[StructLayout(LayoutKind.Sequential, Pack = 4)]
public struct PROPERTYKEY {
    public Guid fmtid;
    public uint pid;
}

[ComImport, Guid("a1567595-4c2f-4574-a6fa-ecef917b9a40"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IPortableDeviceManager {
    [PreserveSig] int GetDevices([In, Out, MarshalAs(UnmanagedType.LPArray, ArraySubType = UnmanagedType.LPWStr)] string[] pPnPDeviceIDs, ref uint pcPnPDeviceIDs);
    [PreserveSig] int RefreshDeviceList();
    [PreserveSig] int GetDeviceFriendlyName([MarshalAs(UnmanagedType.LPWStr)] string pszPnPDeviceID, [Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder pDeviceFriendlyName, ref uint pcchDeviceFriendlyName);
    [PreserveSig] int GetDeviceDescription([MarshalAs(UnmanagedType.LPWStr)] string pszPnPDeviceID, [Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder pDeviceDescription, ref uint pcchDeviceDescription);
    [PreserveSig] int GetDeviceManufacturer([MarshalAs(UnmanagedType.LPWStr)] string pszPnPDeviceID, [Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder pDeviceManufacturer, ref uint pcchDeviceManufacturer);
}

[ComImport, Guid("625e2df8-6392-4cf0-9ad1-3cfa5f17775c"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IPortableDevice {
    [PreserveSig] int Open([MarshalAs(UnmanagedType.LPWStr)] string pszPnPDeviceID, IPortableDeviceValues pClientInfo);
    [PreserveSig] int SendCommand(uint dwFlags, IPortableDeviceValues pParameters, out IPortableDeviceValues ppResults);
    [PreserveSig] int Content(out IPortableDeviceContent ppContent);
    [PreserveSig] int Capabilities(out IPortableDeviceCapabilities ppCapabilities);
    [PreserveSig] int Cancel();
    [PreserveSig] int Close();
}

[ComImport, Guid("6848f6f2-3155-4f86-b6f5-263eeeab3143"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IPortableDeviceValues {
    [PreserveSig] int GetCount(out uint pcelt);
    [PreserveSig] int GetAt(uint index, out PROPERTYKEY pKey, IntPtr pValue);
    [PreserveSig] int SetValue(ref PROPERTYKEY key, IntPtr pValue);
    [PreserveSig] int GetValue(ref PROPERTYKEY key, IntPtr pValue);
    [PreserveSig] int SetStringValue(ref PROPERTYKEY key, [MarshalAs(UnmanagedType.LPWStr)] string Value);
    [PreserveSig] int GetStringValue(ref PROPERTYKEY key, [MarshalAs(UnmanagedType.LPWStr)] out string pValue);
    [PreserveSig] int SetUnsignedIntegerValue(ref PROPERTYKEY key, uint Value);
    [PreserveSig] int GetUnsignedIntegerValue(ref PROPERTYKEY key, out uint pValue);
    [PreserveSig] int SetSignedIntegerValue(ref PROPERTYKEY key, int Value);
    [PreserveSig] int GetSignedIntegerValue(ref PROPERTYKEY key, out int pValue);
    [PreserveSig] int SetUnsignedLargeIntegerValue(ref PROPERTYKEY key, ulong Value);
    [PreserveSig] int GetUnsignedLargeIntegerValue(ref PROPERTYKEY key, out ulong pValue);
    [PreserveSig] int SetSignedLargeIntegerValue(ref PROPERTYKEY key, long Value);
    [PreserveSig] int GetSignedLargeIntegerValue(ref PROPERTYKEY key, out long pValue);
    [PreserveSig] int SetFloatValue(ref PROPERTYKEY key, float Value);
    [PreserveSig] int GetFloatValue(ref PROPERTYKEY key, out float pValue);
    [PreserveSig] int SetErrorValue(ref PROPERTYKEY key, int Value);
    [PreserveSig] int GetErrorValue(ref PROPERTYKEY key, out int pValue);
    [PreserveSig] int SetKeyValue(ref PROPERTYKEY key, ref PROPERTYKEY Value);
    [PreserveSig] int GetKeyValue(ref PROPERTYKEY key, out PROPERTYKEY pValue);
    [PreserveSig] int SetBoolValue(ref PROPERTYKEY key, int Value);
    [PreserveSig] int GetBoolValue(ref PROPERTYKEY key, out int pValue);
    [PreserveSig] int SetIUnknownValue(ref PROPERTYKEY key, [MarshalAs(UnmanagedType.IUnknown)] object pValue);
    [PreserveSig] int GetIUnknownValue(ref PROPERTYKEY key, [MarshalAs(UnmanagedType.IUnknown)] out object ppValue);
    [PreserveSig] int SetGuidValue(ref PROPERTYKEY key, ref Guid Value);
    [PreserveSig] int GetGuidValue(ref PROPERTYKEY key, out Guid pValue);
    [PreserveSig] int SetBufferValue(ref PROPERTYKEY key, [MarshalAs(UnmanagedType.LPArray, SizeParamIndex = 2)] byte[] pValue, uint cbValue);
    [PreserveSig] int GetBufferValue(ref PROPERTYKEY key, out IntPtr ppValue, out uint pcbValue);
    [PreserveSig] int SetIPortableDeviceValuesValue(ref PROPERTYKEY key, IPortableDeviceValues pValue);
    [PreserveSig] int GetIPortableDeviceValuesValue(ref PROPERTYKEY key, out IPortableDeviceValues ppValue);
    [PreserveSig] int SetIPortableDevicePropVariantCollectionValue(ref PROPERTYKEY key, IPortableDevicePropVariantCollection pValue);
    [PreserveSig] int GetIPortableDevicePropVariantCollectionValue(ref PROPERTYKEY key, out IPortableDevicePropVariantCollection ppValue);
}

[ComImport, Guid("89b2e422-4f1b-4316-bcef-a44afea83eb3"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IPortableDevicePropVariantCollection {
    [PreserveSig] int GetCount(out uint pcElems);
    [PreserveSig] int GetAt(uint dwIndex, IntPtr pValue);
    [PreserveSig] int Add(IntPtr pValue);
}

[ComImport, Guid("dada2357-e0ad-492e-98db-dd61c53ba353"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IPortableDeviceKeyCollection {
    [PreserveSig] int GetCount(out uint pcElems);
    [PreserveSig] int GetAt(uint dwIndex, out PROPERTYKEY pKey);
}

[ComImport, Guid("6a96ed84-7c73-4480-9938-bf5af477d426"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IPortableDeviceContent {
    [PreserveSig] int EnumObjects(uint dwFlags, [MarshalAs(UnmanagedType.LPWStr)] string pszParentObjectID, IPortableDeviceValues pFilter, out IntPtr ppEnum);
    [PreserveSig] int Properties(out IPortableDeviceProperties ppProperties);
}

[ComImport, Guid("7f6d695c-03df-4439-a809-59266beee3a6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IPortableDeviceProperties {
    [PreserveSig] int GetSupportedProperties([MarshalAs(UnmanagedType.LPWStr)] string pszObjectID, out IPortableDeviceKeyCollection ppKeys);
    [PreserveSig] int GetPropertyAttributes([MarshalAs(UnmanagedType.LPWStr)] string pszObjectID, ref PROPERTYKEY Key, out IPortableDeviceValues ppAttributes);
    [PreserveSig] int GetValues([MarshalAs(UnmanagedType.LPWStr)] string pszObjectID, IPortableDeviceKeyCollection pKeys, out IPortableDeviceValues ppValues);
}

[ComImport, Guid("2c8c6dbf-e3dc-4061-becc-8542e810d126"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IPortableDeviceCapabilities {
    [PreserveSig] int GetSupportedCommands(out IPortableDeviceKeyCollection ppCommands);
    [PreserveSig] int GetCommandOptions(ref PROPERTYKEY Command, out IPortableDeviceValues ppOptions);
    [PreserveSig] int GetFunctionalCategories(out IPortableDevicePropVariantCollection ppCategories);
    [PreserveSig] int GetFunctionalObjects(ref Guid Category, out IPortableDevicePropVariantCollection ppObjectIDs);
    [PreserveSig] int GetSupportedContentTypes(ref Guid Category, out IPortableDevicePropVariantCollection ppContentTypes);
    [PreserveSig] int GetSupportedFormats(ref Guid ContentType, out IPortableDevicePropVariantCollection ppFormats);
    [PreserveSig] int GetSupportedFormatProperties(ref Guid Format, out IPortableDeviceKeyCollection ppKeys);
    [PreserveSig] int GetFixedPropertyAttributes(ref Guid Format, ref PROPERTYKEY Key, out IPortableDeviceValues ppAttributes);
    [PreserveSig] int Cancel();
    [PreserveSig] int GetSupportedEvents(out IPortableDevicePropVariantCollection ppEvents);
}

public static class WpdNative {
    static readonly Guid CLSID_Manager = new Guid("0af10cec-2ecd-4b92-9581-34f6ae0637f3");
    static readonly Guid CLSID_Device  = new Guid("728a21c5-3d9e-48d7-9810-864848f0f404");
    static readonly Guid CLSID_Values  = new Guid("0c15d503-d017-47ce-9016-7b3f978721cc");
    static readonly Guid CLSID_PvColl  = new Guid("08a99e2f-6d6d-4b80-af5a-baf2bcbe4cb9");

    const string GUID_CLIENT = "204d9f0c-2292-4080-9f42-40664e70f859";
    const string GUID_COMMON = "f0422a9c-5dc8-4440-b5bd-5df28835658a";
    const string GUID_MTPEXT = "4d545058-1a2e-4106-a357-771e0819fc56";
    const string GUID_STORAGE_CAT = "23f05bbc-15de-4c2a-a55b-a9af5ce412ef";

    static readonly Dictionary<string, string> KnownKeys = new Dictionary<string, string> {
        { "26d4979a-e643-4626-9e2b-736dc0c92fdc:2",  "WPD_DEVICE_SYNC_PARTNER" },
        { "26d4979a-e643-4626-9e2b-736dc0c92fdc:3",  "WPD_DEVICE_FIRMWARE_VERSION" },
        { "26d4979a-e643-4626-9e2b-736dc0c92fdc:4",  "WPD_DEVICE_POWER_LEVEL" },
        { "26d4979a-e643-4626-9e2b-736dc0c92fdc:5",  "WPD_DEVICE_POWER_SOURCE" },
        { "26d4979a-e643-4626-9e2b-736dc0c92fdc:6",  "WPD_DEVICE_PROTOCOL" },
        { "26d4979a-e643-4626-9e2b-736dc0c92fdc:7",  "WPD_DEVICE_MANUFACTURER" },
        { "26d4979a-e643-4626-9e2b-736dc0c92fdc:8",  "WPD_DEVICE_MODEL" },
        { "26d4979a-e643-4626-9e2b-736dc0c92fdc:9",  "WPD_DEVICE_SERIAL_NUMBER" },
        { "26d4979a-e643-4626-9e2b-736dc0c92fdc:10", "WPD_DEVICE_SUPPORTS_NON_CONSUMABLE" },
        { "26d4979a-e643-4626-9e2b-736dc0c92fdc:11", "WPD_DEVICE_DATETIME" },
        { "26d4979a-e643-4626-9e2b-736dc0c92fdc:12", "WPD_DEVICE_FRIENDLY_NAME" },
        { "26d4979a-e643-4626-9e2b-736dc0c92fdc:15", "WPD_DEVICE_TYPE" },
        { "26d4979a-e643-4626-9e2b-736dc0c92fdc:16", "WPD_DEVICE_NETWORK_IDENTIFIER" },
        { "ef6b490d-5cd8-437a-affc-da8b60ee4a3c:2",  "WPD_OBJECT_ID" },
        { "ef6b490d-5cd8-437a-affc-da8b60ee4a3c:3",  "WPD_OBJECT_PARENT_ID" },
        { "ef6b490d-5cd8-437a-affc-da8b60ee4a3c:4",  "WPD_OBJECT_NAME" },
        { "ef6b490d-5cd8-437a-affc-da8b60ee4a3c:5",  "WPD_OBJECT_PERSISTENT_UNIQUE_ID" },
        { "ef6b490d-5cd8-437a-affc-da8b60ee4a3c:6",  "WPD_OBJECT_FORMAT" },
        { "ef6b490d-5cd8-437a-affc-da8b60ee4a3c:7",  "WPD_OBJECT_CONTENT_TYPE" },
        { "ef6b490d-5cd8-437a-affc-da8b60ee4a3c:12", "WPD_OBJECT_CAN_DELETE" },
        { "ef6b490d-5cd8-437a-affc-da8b60ee4a3c:13", "WPD_OBJECT_CONTAINER_FUNCTIONAL_OBJECT_ID" },
        { "01a3057a-74d6-4e80-bea7-dc4c212ce50a:2",  "WPD_STORAGE_TYPE" },
        { "01a3057a-74d6-4e80-bea7-dc4c212ce50a:3",  "WPD_STORAGE_FILE_SYSTEM_TYPE" },
        { "01a3057a-74d6-4e80-bea7-dc4c212ce50a:4",  "WPD_STORAGE_CAPACITY" },
        { "01a3057a-74d6-4e80-bea7-dc4c212ce50a:5",  "WPD_STORAGE_FREE_SPACE_IN_BYTES" },
        { "01a3057a-74d6-4e80-bea7-dc4c212ce50a:6",  "WPD_STORAGE_FREE_SPACE_IN_OBJECTS" },
        { "01a3057a-74d6-4e80-bea7-dc4c212ce50a:7",  "WPD_STORAGE_DESCRIPTION" },
        { "01a3057a-74d6-4e80-bea7-dc4c212ce50a:8",  "WPD_STORAGE_SERIAL_NUMBER" },
        { "01a3057a-74d6-4e80-bea7-dc4c212ce50a:12", "WPD_STORAGE_ACCESS_CAPABILITY" }
    };

    static PROPERTYKEY Key(string guid, uint pid) {
        return new PROPERTYKEY { fmtid = new Guid(guid), pid = pid };
    }

    [DllImport("ole32.dll")]
    static extern int PropVariantClear(IntPtr pvar);

    static object DecodePV(IntPtr pv) {
        ushort vt = (ushort)Marshal.ReadInt16(pv, 0);
        if (vt == 0 || vt == 1) return null;
        if (vt == 3)  return Marshal.ReadInt32(pv, 8);
        if (vt == 10) return string.Format("0x{0:X8}", (uint)Marshal.ReadInt32(pv, 8));
        if (vt == 11) return Marshal.ReadInt16(pv, 8) != 0;
        if (vt == 17) return (uint)Marshal.ReadByte(pv, 8);
        if (vt == 18) return (uint)(ushort)Marshal.ReadInt16(pv, 8);
        if (vt == 19) return (uint)Marshal.ReadInt32(pv, 8);
        if (vt == 21) return (ulong)Marshal.ReadInt64(pv, 8);
        if (vt == 31 || vt == 30) {
            IntPtr pStr = Marshal.ReadIntPtr(pv, 8);
            return pStr == IntPtr.Zero ? "" : (vt == 31 ? Marshal.PtrToStringUni(pStr) : Marshal.PtrToStringAnsi(pStr));
        }
        if (vt == 72) {
            IntPtr pGuid = Marshal.ReadIntPtr(pv, 8);
            if (pGuid == IntPtr.Zero) return Guid.Empty.ToString();
            byte[] b = new byte[16];
            Marshal.Copy(pGuid, b, 0, 16);
            return new Guid(b).ToString();
        }
        if (vt == 0x1011) {
            uint cnt = (uint)Marshal.ReadInt32(pv, 8);
            IntPtr pData = Marshal.ReadIntPtr(pv, 16);
            byte[] b = new byte[cnt];
            if (cnt > 0 && pData != IntPtr.Zero) Marshal.Copy(pData, b, 0, (int)cnt);
            return BitConverter.ToString(b).Replace("-", "");
        }
        return string.Format("<vt=0x{0:X4}>", vt);
    }

    static IPortableDeviceManager NewMgr() { return (IPortableDeviceManager)Activator.CreateInstance(Type.GetTypeFromCLSID(CLSID_Manager, true)); }
    static IPortableDevice NewDev()        { return (IPortableDevice)Activator.CreateInstance(Type.GetTypeFromCLSID(CLSID_Device, true)); }
    static IPortableDeviceValues NewVals() { return (IPortableDeviceValues)Activator.CreateInstance(Type.GetTypeFromCLSID(CLSID_Values, true)); }
    static IPortableDevicePropVariantCollection NewPvColl() { return (IPortableDevicePropVariantCollection)Activator.CreateInstance(Type.GetTypeFromCLSID(CLSID_PvColl, true)); }

    public static Dictionary<string, object> ParsePtpDeviceInfo(byte[] data) {
        int off = 0;
        Func<ushort> u16 = () => { ushort v = BitConverter.ToUInt16(data, off); off += 2; return v; };
        Func<uint>   u32 = () => { uint   v = BitConverter.ToUInt32(data, off); off += 4; return v; };
        Func<string> ptpStr = () => {
            byte len = data[off++];
            if (len == 0) return "";
            string s = Encoding.Unicode.GetString(data, off, len * 2);
            off += len * 2;
            return s.TrimEnd('\0');
        };
        Func<List<string>> u16Arr = () => {
            uint n = u32();
            var list = new List<string>();
            for (uint i = 0; i < n; i++) list.Add(string.Format("0x{0:X4}", u16()));
            return list;
        };

        var d = new Dictionary<string, object>();
        d["StandardVersion"] = u16();
        d["VendorExtensionID"] = string.Format("0x{0:X8}", u32());
        d["VendorExtensionVersion"] = u16();
        d["VendorExtensionDesc"] = ptpStr();
        d["FunctionalMode"] = string.Format("0x{0:X4}", u16());
        d["OperationsSupported"] = u16Arr();
        d["EventsSupported"] = u16Arr();
        d["DevicePropertiesSupported"] = u16Arr();
        d["CaptureFormats"] = u16Arr();
        d["ImageFormats"] = u16Arr();
        d["Manufacturer"] = ptpStr();
        d["Model"] = ptpStr();
        d["DeviceVersion"] = ptpStr();
        d["SerialNumber"] = ptpStr();
        return d;
    }

    static Dictionary<string, object> ReadProps(IPortableDeviceProperties propsApi, string objId) {
        var dict = new Dictionary<string, object>();
        IPortableDeviceValues vals;
        int hr = propsApi.GetValues(objId, null, out vals);
        if (hr != 0 || vals == null) { dict["_error"] = string.Format("0x{0:X8}", (uint)hr); return dict; }
        uint cnt; vals.GetCount(out cnt);
        IntPtr pv = Marshal.AllocCoTaskMem(24);
        try {
            for (uint i = 0; i < cnt; i++) {
                PROPERTYKEY pk;
                if (vals.GetAt(i, out pk, pv) == 0) {
                    string ks = pk.fmtid.ToString() + ":" + pk.pid;
                    string name = KnownKeys.ContainsKey(ks) ? (KnownKeys[ks] + " (" + ks + ")") : ks;
                    dict[name] = DecodePV(pv);
                    PropVariantClear(pv);
                }
            }
        } finally { Marshal.FreeCoTaskMem(pv); }
        return dict;
    }

    public static void SelfTest() {
        var v = NewVals();
        var k = Key(GUID_CLIENT, 2);
        v.SetStringValue(ref k, "W730-SelfTest");
        string s;
        int hr = v.GetStringValue(ref k, out s);
        if (hr != 0 || s != "W730-SelfTest") throw new Exception("COM PortableDeviceValues self-test failed");

        using (var ms = new MemoryStream())
        using (var bw = new BinaryWriter(ms)) {
            bw.Write((ushort)100); bw.Write((uint)17); bw.Write((ushort)100); bw.Write((byte)0); bw.Write((ushort)0);
            bw.Write((uint)1); bw.Write((ushort)0x1001);
            bw.Write((uint)0); bw.Write((uint)0); bw.Write((uint)0);
            bw.Write((uint)1); bw.Write((ushort)0x3801);
            foreach (var str in new[] { "Sony", "W", "1.0", "S" }) {
                var b = Encoding.Unicode.GetBytes(str + "\0");
                bw.Write((byte)(str.Length + 1));
                bw.Write(b);
            }
            var parsed = ParsePtpDeviceInfo(ms.ToArray());
            var ops = (List<string>)parsed["OperationsSupported"];
            if ((string)parsed["VendorExtensionID"] != "0x00000011" || ops[0] != "0x1001" || (string)parsed["DeviceVersion"] != "1.0") {
                throw new Exception("PTP DeviceInfo parser self-test failed");
            }
        }
    }

    public static List<Dictionary<string, object>> Probe(string vidFilter, bool readDeviceInfo, bool allowDefaultOpen) {
        var mgr = NewMgr();
        mgr.RefreshDeviceList();
        uint cnt = 0;
        mgr.GetDevices(null, ref cnt);
        var outList = new List<Dictionary<string, object>>();
        if (cnt == 0) return outList;

        string[] ids = new string[cnt];
        int hr = mgr.GetDevices(ids, ref cnt);
        if (hr != 0) throw new Exception(string.Format("GetDevices failed: 0x{0:X8}", (uint)hr));

        foreach (string devId in ids) {
            if (!string.IsNullOrEmpty(vidFilter) && devId.IndexOf(vidFilter, StringComparison.OrdinalIgnoreCase) < 0) continue;

            var ci = NewVals();
            var kName = Key(GUID_CLIENT, 2); var kMaj = Key(GUID_CLIENT, 3);
            var kMin = Key(GUID_CLIENT, 4); var kRev = Key(GUID_CLIENT, 5); var kAcc = Key(GUID_CLIENT, 9);
            ci.SetStringValue(ref kName, "DSC-W730-ReadOnly-Probe");
            ci.SetUnsignedIntegerValue(ref kMaj, 1);
            ci.SetUnsignedIntegerValue(ref kMin, 0);
            ci.SetUnsignedIntegerValue(ref kRev, 0);
            if (!allowDefaultOpen) ci.SetUnsignedIntegerValue(ref kAcc, 0x80000000u);

            var dev = NewDev();
            string accessMode = allowDefaultOpen ? "DEFAULT" : "GENERIC_READ";
            int hrOpen = dev.Open(devId, ci);
            if (hrOpen != 0 && !allowDefaultOpen) {
                accessMode = "DEFAULT_Fallback";
                var ci2 = NewVals();
                ci2.SetStringValue(ref kName, "DSC-W730-ReadOnly-Probe");
                ci2.SetUnsignedIntegerValue(ref kMaj, 1);
                ci2.SetUnsignedIntegerValue(ref kMin, 0);
                ci2.SetUnsignedIntegerValue(ref kRev, 0);
                hrOpen = dev.Open(devId, ci2);
            }
            if (hrOpen != 0) throw new Exception(string.Format("Open failed: 0x{0:X8}", (uint)hrOpen));

            try {
                IPortableDeviceContent content; dev.Content(out content);
                IPortableDeviceProperties propsApi; content.Properties(out propsApi);
                IPortableDeviceCapabilities caps; dev.Capabilities(out caps);

                var rec = new Dictionary<string, object>();
                rec["pnp_device_id"] = devId;
                rec["open_access_mode"] = accessMode;
                rec["device_properties"] = ReadProps(propsApi, "DEVICE");

                // Functional categories & storages
                var catsOut = new List<Dictionary<string, object>>();
                var storagesOut = new List<Dictionary<string, object>>();
                IPortableDevicePropVariantCollection catColl;
                caps.GetFunctionalCategories(out catColl);
                uint catCnt; catColl.GetCount(out catCnt);
                IntPtr pv = Marshal.AllocCoTaskMem(24);
                try {
                    for (uint i = 0; i < catCnt; i++) {
                        if (catColl.GetAt(i, pv) == 0) {
                            string gStr = (string)DecodePV(pv); PropVariantClear(pv);
                            Guid g = new Guid(gStr);
                            IPortableDevicePropVariantCollection objColl;
                            var oids = new List<string>();
                            if (caps.GetFunctionalObjects(ref g, out objColl) == 0 && objColl != null) {
                                uint oc; objColl.GetCount(out oc);
                                for (uint j = 0; j < oc; j++) {
                                    if (objColl.GetAt(j, pv) == 0) {
                                        string oid = (string)DecodePV(pv); PropVariantClear(pv);
                                        oids.Add(oid);
                                        if (string.Equals(gStr, GUID_STORAGE_CAT, StringComparison.OrdinalIgnoreCase)) {
                                            storagesOut.Add(new Dictionary<string, object> {
                                                { "object_id", oid },
                                                { "properties", ReadProps(propsApi, oid) }
                                            });
                                        }
                                    }
                                }
                            }
                            catsOut.Add(new Dictionary<string, object> { { "category_guid", gStr }, { "object_ids", oids } });
                        }
                    }
                } finally { Marshal.FreeCoTaskMem(pv); }
                rec["functional_categories"] = catsOut;
                rec["storages"] = storagesOut;

                // Supported WPD commands
                var wpdCmds = new List<string>();
                IPortableDeviceKeyCollection cmdColl;
                caps.GetSupportedCommands(out cmdColl);
                uint cmdCnt; cmdColl.GetCount(out cmdCnt);
                for (uint i = 0; i < cmdCnt; i++) {
                    PROPERTYKEY pk;
                    if (cmdColl.GetAt(i, out pk) == 0) wpdCmds.Add(pk.fmtid.ToString() + ":" + pk.pid);
                }
                rec["supported_wpd_commands"] = wpdCmds;

                // Supported vendor opcodes via WPD_COMMAND_MTP_EXT_GET_SUPPORTED_VENDOR_OPCODES (pid 11)
                var vOps = new Dictionary<string, object>();
                var pIn = NewVals();
                var kCat = Key(GUID_COMMON, 1001); var kCmd = Key(GUID_COMMON, 1002);
                Guid gMtp = new Guid(GUID_MTPEXT);
                pIn.SetGuidValue(ref kCat, ref gMtp);
                pIn.SetUnsignedIntegerValue(ref kCmd, 11);
                IPortableDeviceValues pOut;
                int hrV = dev.SendCommand(0, pIn, out pOut);
                vOps["send_hresult"] = string.Format("0x{0:X8}", (uint)hrV);
                if (hrV == 0 && pOut != null) {
                    var kResHr = Key(GUID_COMMON, 1003);
                    int cmdHr;
                    if (pOut.GetErrorValue(ref kResHr, out cmdHr) == 0) vOps["common_hresult"] = string.Format("0x{0:X8}", (uint)cmdHr);
                    var kOps = Key(GUID_MTPEXT, 1005);
                    IPortableDevicePropVariantCollection opColl;
                    int hrOps = pOut.GetIPortableDevicePropVariantCollectionValue(ref kOps, out opColl);
                    vOps["get_opcodes_hresult"] = string.Format("0x{0:X8}", (uint)hrOps);
                    if (hrOps == 0 && opColl != null) {
                        var ops = new List<string>();
                        uint oc2; opColl.GetCount(out oc2);
                        IntPtr pv2 = Marshal.AllocCoTaskMem(24);
                        try {
                            for (uint k = 0; k < oc2; k++) {
                                if (opColl.GetAt(k, pv2) == 0) {
                                    uint val = Convert.ToUInt32(DecodePV(pv2));
                                    ops.Add(string.Format("0x{0:X4}", val));
                                    PropVariantClear(pv2);
                                }
                            }
                        } finally { Marshal.FreeCoTaskMem(pv2); }
                        vOps["opcodes"] = ops;
                    }
                }
                rec["mtp_ext_vendor_opcodes"] = vOps;

                // Optional strictly read-only ISO 15740 GetDeviceInfo (0x1001)
                if (readDeviceInfo) {
                    var rdi = new Dictionary<string, object> { { "opcode", "0x1001" } };
                    var pDevIn = NewVals();
                    pDevIn.SetGuidValue(ref kCat, ref gMtp);
                    pDevIn.SetUnsignedIntegerValue(ref kCmd, 13);
                    var kOpCode = Key(GUID_MTPEXT, 1001); var kOpParams = Key(GUID_MTPEXT, 1002);
                    pDevIn.SetUnsignedIntegerValue(ref kOpCode, 0x1001);
                    pDevIn.SetIPortableDevicePropVariantCollectionValue(ref kOpParams, NewPvColl());
                    IPortableDeviceValues pDevOut;
                    int hrD = dev.SendCommand(0, pDevIn, out pDevOut);
                    rdi["init_hresult"] = string.Format("0x{0:X8}", (uint)hrD);
                    if (hrD == 0 && pDevOut != null) {
                        var kCtx = Key(GUID_MTPEXT, 1006); var kTot = Key(GUID_MTPEXT, 1007);
                        var kResHr2 = Key(GUID_COMMON, 1003); int ch2;
                        if (pDevOut.GetErrorValue(ref kResHr2, out ch2) == 0) rdi["init_common_hresult"] = string.Format("0x{0:X8}", (uint)ch2);
                        string ctx = "";
                        if (pDevOut.GetStringValue(ref kCtx, out ctx) == 0 && !string.IsNullOrEmpty(ctx)) {
                            ulong total = 0;
                            pDevOut.GetUnsignedLargeIntegerValue(ref kTot, out total);
                            rdi["total_bytes"] = total;
                            byte[] buf = new byte[total];
                            uint offset = 0;
                            var kToRead = Key(GUID_MTPEXT, 1008);
                            var kNumRead = Key(GUID_MTPEXT, 1009);
                            var kData = Key(GUID_MTPEXT, 1012);
                            while (offset < total) {
                                uint want = (uint)Math.Min(65536UL, total - offset);
                                var pReadIn = NewVals();
                                pReadIn.SetGuidValue(ref kCat, ref gMtp);
                                pReadIn.SetUnsignedIntegerValue(ref kCmd, 15);
                                pReadIn.SetStringValue(ref kCtx, ctx);
                                pReadIn.SetUnsignedIntegerValue(ref kToRead, want);
                                pReadIn.SetBufferValue(ref kData, new byte[want], want);
                                IPortableDeviceValues pReadOut;
                                int hrR = dev.SendCommand(0, pReadIn, out pReadOut);
                                if (hrR != 0) { rdi["read_hresult"] = string.Format("0x{0:X8}", (uint)hrR); break; }
                                uint got = 0; pReadOut.GetUnsignedIntegerValue(ref kNumRead, out got);
                                IntPtr pChunk; uint cbChunk;
                                if (pReadOut.GetBufferValue(ref kData, out pChunk, out cbChunk) == 0 && pChunk != IntPtr.Zero) {
                                    Marshal.Copy(pChunk, buf, (int)offset, (int)Math.Min(got, cbChunk));
                                    Marshal.FreeCoTaskMem(pChunk);
                                }
                                if (got == 0) break;
                                offset += got;
                            }
                            var pEndIn = NewVals();
                            pEndIn.SetGuidValue(ref kCat, ref gMtp);
                            pEndIn.SetUnsignedIntegerValue(ref kCmd, 17);
                            pEndIn.SetStringValue(ref kCtx, ctx);
                            IPortableDeviceValues pEndOut;
                            dev.SendCommand(0, pEndIn, out pEndOut);
                            if (pEndOut != null) {
                                var kResp = Key(GUID_MTPEXT, 1003); uint rc;
                                if (pEndOut.GetUnsignedIntegerValue(ref kResp, out rc) == 0) rdi["mtp_response_code"] = string.Format("0x{0:X4}", rc);
                            }
                            if (offset == total && total > 0) {
                                rdi["raw_hex"] = BitConverter.ToString(buf).Replace("-", "");
                                rdi["parsed"] = ParsePtpDeviceInfo(buf);
                            }
                        } else {
                            var kResp2 = Key(GUID_MTPEXT, 1003); uint rc2;
                            if (pDevOut.GetUnsignedIntegerValue(ref kResp2, out rc2) == 0) rdi["mtp_response_code"] = string.Format("0x{0:X4}", rc2);
                        }
                    }
                    rec["ptp_raw_device_info"] = rdi;
                }

                outList.Add(rec);
            } finally {
                dev.Close();
            }
        }
        return outList;
    }
}
"@

if ($SelfTest) {
    [WpdNative]::SelfTest()
    Write-Output "self-test passed"
    exit 0
}

$results = [WpdNative]::Probe($VidFilter, [bool]$ReadDeviceInfo, [bool]$AllowDefaultOpen)
$json = $results | ConvertTo-Json -Depth 10
if ($Out) {
    $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    $fullOut = Join-Path (Resolve-Path -LiteralPath (Split-Path -Parent $Out)) (Split-Path -Leaf $Out)
    [System.IO.File]::WriteAllText($fullOut, $json, $utf8NoBom)
    Write-Output "Wrote $Out ($($results.Count) device(s))"
} else {
    Write-Output $json
}
