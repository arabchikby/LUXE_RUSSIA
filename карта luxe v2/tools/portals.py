"""Optional SA-MP filterscript. A separate physical address per room, as in I1.IPL."""
def generate(root,entries):
    server=root/'server'
    server.mkdir(exist_ok=True)
    rows=[]
    for e in entries:
        values=(*e['door'],*e['inside'],e['angle'])
        rows.append('    {'+', '.join(f'{v:.4f}' for v in values)+'}')
    src="""#define FILTERSCRIPT
#include <a_samp>

static const Float:Passages[][7] = {
"""+',\n'.join(rows)+"""
};

static Text3D:Labels[sizeof(Passages)][2];
static Pending[MAX_PLAYERS];
static Timers[MAX_PLAYERS];

forward FinishPassage(playerid);

public FinishPassage(playerid)
{
    if (!Pending[playerid]) return 1;
    Timers[playerid] = 0;
    Pending[playerid] = 0;
    if (IsPlayerConnected(playerid)) TogglePlayerControllable(playerid, 1);
    return 1;
}

public OnPlayerDisconnect(playerid, reason)
{
    if (Timers[playerid]) KillTimer(Timers[playerid]);
    Pending[playerid] = Timers[playerid] = 0;
    return 1;
}

public OnFilterScriptExit()
{
    for (new i=0; i<sizeof(Passages); i++)
        for (new j=0; j<2; j++)
            if (Labels[i][j] != Text3D:INVALID_3DTEXT_ID) Delete3DTextLabel(Labels[i][j]);
    for (new i=0; i<MAX_PLAYERS; i++)
    {
        if (Timers[i]) KillTimer(Timers[i]);
        FinishPassage(i);
    }
    return 1;
}

public OnFilterScriptInit()
{
    for (new i=0; i<sizeof(Passages); i++)
    {
        Labels[i][0] = Create3DTextLabel("/enter", 0xFFE2A3FF, Passages[i][0], Passages[i][1], Passages[i][2]+0.6, 12.0, 0, 1);
        Labels[i][1] = Create3DTextLabel("/exit", 0xFFE2A3FF, Passages[i][3], Passages[i][4], Passages[i][5]+0.6, 7.0, 0, 1);
    }
    print("LUXE V2 | /enter and /exit online");
    return 1;
}

public OnPlayerCommandText(playerid, cmdtext[])
{
    new bool:back = !strcmp(cmdtext, "/exit", true);
    if (!back && strcmp(cmdtext, "/enter", true)) return 0;
    if (GetPlayerState(playerid) != PLAYER_STATE_ONFOOT || GetPlayerInterior(playerid) != 0
        || GetPlayerVirtualWorld(playerid) != 0) return 0;
    new i = back ? 3 : 0;
    new j = 3-i;
    for (new k = 0; k < sizeof(Passages); k++)
    {
        if (!IsPlayerInRangeOfPoint(playerid, 2.5, Passages[k][i], Passages[k][i+1], Passages[k][i+2])) continue;
        // Example for the test server. Apply ownership checks here before a live deployment.
        if (Pending[playerid]) return 1;
        // Allow client-side streaming before restoring movement.
        Pending[playerid] = 1;
        TogglePlayerControllable(playerid, 0);
        Timers[playerid] = SetTimerEx("FinishPassage", 1400, false, "i", playerid);
        if (!Timers[playerid])
        {
            FinishPassage(playerid);
            return 1;
        }
        SetPlayerPos(playerid, Passages[k][j], Passages[k][j+1], Passages[k][j+2]);
        SetPlayerFacingAngle(playerid, back ? Passages[k][6] : 0.0);
        SetCameraBehindPlayer(playerid);
        return 1;
    }
    return 0;
}
"""
    (server/'luxe_v2.pwn').write_text(src,encoding='ascii')
