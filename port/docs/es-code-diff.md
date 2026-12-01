# Spanish executable: code changes

467 instructions in 96 functions.


## func_00100008 (0x001001d8)

- `0x001001d8` `addiu $a0, $a0, -0x3380` → `addiu $v1, $a0, -0x380`

## H_SfdPlay_UpdateTask (0x0010acc4)

- `0x0010acc4` `lh $v1, 0x1ea($s3)` → `jal 0x7c8da4`
- `0x0010acc8` `sll $v0, $v1, 2` → `lh $v1, 0x1ea($s3)`
- `0x0010acfc` `lh $v1, 0x1ea($s3)` → `jal 0x7c8da4`
- `0x0010ad00` `sll $v0, $v1, 2` → `lh $v1, 0x1ea($s3)`

## H_SfdPlayCmd_MOVIE_SYNC (0x0010bf68)

- `0x0010bf68` `jr $ra` → `j 0x7c8e00`

## func_00119f10 (0x0011a014)

- `0x0011a014` `lui $a0, 0x5d` → `lui $a0, 0x5e`
- `0x0011a018` `addiu $a0, $a0, 0x7ae0` → `addiu $a0, $a0, 0x2b30`

## h_campDrawRootUi (0x0011c044)

- `0x0011c044` `lui $v0, 0x4224` → `lui $v0, 0x42a2`
- `0x0011c0cc` `jal 0x17d920` → `jal 0x17da40`
- `0x0011c0f0` `jal 0x17d920` → `jal 0x17da40`
- `0x0011c14c` `jal 0x17d920` → `jal 0x17da40`
- `0x0011c1d4` `jal 0x17da40` → `jal 0x17d920`
- `0x0011c1f8` `jal 0x17da40` → `jal 0x17d920`
- `0x0011c254` `jal 0x17da40` → `jal 0x17d920`
- `0x0011c3d0` `lui $v0, 0x43e1` → `lui $v0, 0x43cd`
- `0x0011c418` `lui $v0, 0x4230` → `lui $v0, 0x4260`

## h_campUpdateRootMenuEntryTransition (0x0011d1c8)

- `0x0011d1c8` `addiu $v0, $zero, 0x2ff` → `ori $v0, $zero, 0x32c`
- `0x0011d228` `lui $v0, 0x433e` → `lui $v0, 0x435b`
- `0x0011d260` `lui $v0, 0x4301` → `lui $v0, 0x432e`
- `0x0011d2e0` `lui $v0, 0x433e` → `lui $v0, 0x435b`
- `0x0011d318` `lui $v0, 0x4301` → `lui $v0, 0x432e`

## h_campUpdateRootMenuEntryFadeOut (0x0011d8a4)

- `0x0011d8a4` `addiu $v0, $zero, 0x2ff` → `ori $v0, $zero, 0x32c`
- `0x0011d904` `lui $v0, 0x433e` → `lui $v0, 0x435b`
- `0x0011d93c` `lui $v0, 0x4301` → `lui $v0, 0x432e`
- `0x0011d9bc` `lui $v0, 0x433e` → `lui $v0, 0x435b`
- `0x0011d9f4` `lui $v0, 0x4301` → `lui $v0, 0x432e`

## h_campUpdateRootMenuEntryFinish (0x0011de0c)

- `0x0011de0c` `addiu $v0, $zero, 0x2ff` → `ori $v0, $zero, 0x32c`
- `0x0011de6c` `lui $v0, 0x433e` → `lui $v0, 0x435b`
- `0x0011dea4` `lui $v0, 0x4301` → `lui $v0, 0x432e`
- `0x0011df24` `lui $v0, 0x433e` → `lui $v0, 0x435b`
- `0x0011df5c` `lui $v0, 0x4301` → `lui $v0, 0x432e`

## h_campUpdateRootMenuSelectionEffect (0x0011e1a0)

- `0x0011e1a0` `addiu $v0, $zero, 0x2ff` → `ori $v0, $zero, 0x32c`
- `0x0011e200` `lui $v0, 0x433e` → `lui $v0, 0x435b`
- `0x0011e238` `lui $v0, 0x4301` → `lui $v0, 0x432e`
- `0x0011e2b8` `lui $v0, 0x433e` → `lui $v0, 0x435b`
- `0x0011e2f0` `lui $v0, 0x4301` → `lui $v0, 0x432e`

## func_00125740 (0x00125914)

- `0x00125914` `lui $v0, 0x42d2` → `lui $v0, 0x42b8`

## func_00125b40 (0x00125bd4)

- `0x00125bd4` `lui $v0, 0x42d2` → `lui $v0, 0x42b8`

## func_00125d70 (0x00126218)

- `0x00126218` `addiu $v0, $zero, 0x231` → `ori $v0, $zero, 0x225`
- `0x0012625c` `lui $v0, 0x43bf` → `lui $v0, 0x43b2`
- `0x00126438` `addiu $v0, $zero, 0x231` → `ori $v0, $zero, 0x225`
- `0x0012647c` `lui $v0, 0x43bf` → `lui $v0, 0x43b2`
- `0x0012662c` `addiu $v0, $zero, 0x231` → `ori $v0, $zero, 0x225`
- `0x00126670` `lui $v0, 0x43bf` → `lui $v0, 0x43b2`

## func_00129b30 (0x00129e50)

- `0x00129e50` `addiu $v0, $zero, 0x231` → `ori $v0, $zero, 0x225`
- `0x00129e94` `addiu $v0, $zero, 0x169` → `ori $v0, $zero, 0x167`

## func_0012a560 (0x0012a6fc)

- `0x0012a6fc` `addiu $v0, $zero, 0x231` → `ori $v0, $zero, 0x225`
- `0x0012a740` `addiu $v0, $zero, 0x169` → `ori $v0, $zero, 0x167`

## func_0012ac60 (0x0012ad9c)

- `0x0012ad9c` `addiu $v0, $zero, 0x231` → `ori $v0, $zero, 0x225`
- `0x0012ade0` `addiu $v0, $zero, 0x169` → `ori $v0, $zero, 0x167`

## func_0012e3b0 (0x0012f624)

- `0x0012f624` `lui $v0, 0x41e0` → `lui $v0, 0x4270`
- `0x0012f670` `lui $v0, 0x41e0` → `lui $v0, 0x4220`

## func_0012f6d0 (0x00130d80)

- `0x00130d80` `lui $v0, 0x41f0` → `lui $v0, 0x4208`
- `0x00130dcc` `lui $v0, 0x41e0` → `lui $v0, 0x4220`

## func_00133180 (0x00133258)

- `0x00133258` `lui $v0, 0x42d2` → `lui $v0, 0x42b8`

## func_001332f0 (0x001333c8)

- `0x001333c8` `lui $v0, 0x42d2` → `lui $v0, 0x42b8`

## func_00133460 (0x00133538)

- `0x00133538` `lui $v0, 0x42d2` → `lui $v0, 0x42b8`

## func_00133e10 (0x00134034)

- `0x00134034` `addiu $v0, $zero, 0x1af` → `ori $v0, $zero, 0x1a3`
- `0x00134070` `addiu $v0, $zero, 0x20f` → `ori $v0, $zero, 0x202`
- `0x001340b0` `lui $v0, 0x43a8` → `lui $v0, 0x439e`

## func_001345b0 (0x0013484c)

- `0x0013484c` `addiu $v0, $zero, 0x1b1` → `ori $v0, $zero, 0x1a6`
- `0x001348a0` `lui $v0, 0x4208` → `lui $v0, 0x423c`

## func_001380e0 (0x001386f4)

- `0x001386f4` `addiu $v0, $zero, 0x1d1` → `ori $v0, $zero, 0x1c4`
- `0x00138730` `addiu $v0, $zero, 0x231` → `ori $v0, $zero, 0x224`

## func_001387b0 (0x00138dc0)

- `0x00138dc0` `addiu $v0, $zero, 0x1d1` → `ori $v0, $zero, 0x1c4`
- `0x00138dfc` `addiu $v0, $zero, 0x231` → `ori $v0, $zero, 0x224`

## func_00139fc0 (0x0013aa00)

- `0x0013aa00` `addiu $v0, $zero, 0x231` → `ori $v0, $zero, 0x224`
- `0x0013aa48` `addiu $v0, $zero, 0x1ab` → `ori $v0, $zero, 0x1a4`

## func_0013e710 (0x0013e7cc)

- `0x0013e7cc` `lui $v0, 0x4000` → `lui $v0, 0xc040`
- `0x0013e824` `lui $v0, 0x43f8` → `lui $v0, 0x43f5`
- `0x0013e93c` `lui $v1, 0x4170` → `lui $v1, 0x40a0`
- `0x0013e974` `lui $v1, 0x425c` → `lui $v1, 0x4234`
- `0x0013ea8c` `lui $v1, 0x4120` → `lui $v1, 0`

## func_00141660 (0x00141760)

- `0x00141760` `lui $v0, 0x439f` → `lui $v0, 0x43a5`
- `0x001417d4` `addiu $v0, $zero, 0x155` → `ori $v0, $zero, 0x160`
- `0x00141854` `lui $v0, 0x43f2` → `lui $v0, 0x43ed`
- `0x001418c8` `addiu $v0, $zero, 0x1fb` → `ori $v0, $zero, 0x1f1`
- `0x00141e80` `lui $v0, 0x4278` → `lui $v0, 0x4200`

## func_00141fb0 (0x00142090)

- `0x00142090` `addiu $v0, $zero, 0x213` → `ori $v0, $zero, 0x205`
- `0x001420e0` `lui $v0, 0x439f` → `lui $v0, 0x43a5`
- `0x00142130` `addiu $v0, $zero, 0x155` → `ori $v0, $zero, 0x160`
- `0x0014218c` `lui $v0, 0x43f2` → `lui $v0, 0x43ed`
- `0x001421dc` `addiu $v0, $zero, 0x1fb` → `ori $v0, $zero, 0x1f1`
- `0x00142798` `lui $v0, 0x4278` → `lui $v0, 0x4200`

## func_00142930 (0x00142a18)

- `0x00142a18` `addiu $v0, $zero, 0x213` → `ori $v0, $zero, 0x205`
- `0x00142a74` `lui $v0, 0x439f` → `lui $v0, 0x43a5`
- `0x00142ac4` `addiu $v0, $zero, 0x155` → `ori $v0, $zero, 0x160`
- `0x00142b20` `lui $v0, 0x43f2` → `lui $v0, 0x43ed`
- `0x00142b70` `addiu $v0, $zero, 0x1fb` → `ori $v0, $zero, 0x1f1`
- `0x00143150` `lui $v0, 0x4278` → `lui $v0, 0x4200`

## func_001432f0 (0x001433a8)

- `0x001433a8` `lui $v0, 0x439f` → `lui $v0, 0x43a5`
- `0x001433f8` `addiu $v0, $zero, 0x155` → `ori $v0, $zero, 0x160`
- `0x00143454` `lui $v0, 0x43f2` → `lui $v0, 0x43ed`
- `0x001434a4` `addiu $v0, $zero, 0x1fb` → `ori $v0, $zero, 0x1f1`
- `0x00143918` `lui $v0, 0x4278` → `lui $v0, 0x4200`

## func_00143ee0 (0x0014400c)

- `0x0014400c` `lui $v0, 0x439f` → `lui $v0, 0x43a5`
- `0x0014405c` `addiu $v0, $zero, 0x155` → `ori $v0, $zero, 0x160`
- `0x001440b8` `lui $v0, 0x43f2` → `lui $v0, 0x43ed`
- `0x00144108` `addiu $v0, $zero, 0x1fb` → `ori $v0, $zero, 0x1f1`
- `0x00144638` `lui $v0, 0x4278` → `lui $v0, 0x4200`

## func_00144910 (0x00144a50)

- `0x00144a50` `lui $v0, 0x439f` → `lui $v0, 0x43a5`
- `0x00144aa0` `addiu $v0, $zero, 0x155` → `ori $v0, $zero, 0x160`
- `0x00144afc` `lui $v0, 0x43f2` → `lui $v0, 0x43ed`
- `0x00144b4c` `addiu $v0, $zero, 0x1fb` → `ori $v0, $zero, 0x1f1`
- `0x00145084` `lui $v0, 0x4278` → `lui $v0, 0x4200`

## func_00145520 (0x001465d0)

- `0x001465d0` `lui $v0, 0x4376` → `lui $v0, 0x435d`
- `0x00146608` `lui $v0, 0x43a1` → `lui $v0, 0x439b`
- `0x00146670` `lui $v0, 0x4200` → `lui $v0, 0x40e0`
- `0x001466a8` `lui $v0, 0x42d8` → `lui $v0, 0x42c0`

## func_00146710 (0x00146800)

- `0x00146800` `lui $v0, 0x439f` → `lui $v0, 0x43a5`
- `0x0014686c` `addiu $v0, $zero, 0x155` → `ori $v0, $zero, 0x160`
- `0x001468e0` `lui $v0, 0x43f2` → `lui $v0, 0x43ed`
- `0x0014694c` `addiu $v0, $zero, 0x1fb` → `ori $v0, $zero, 0x1f1`
- `0x00146eb4` `lui $v0, 0x4278` → `lui $v0, 0x4200`
- `0x00147084` `lui $v0, 0x42e0` → `lui $v0, 0x42f8`
- `0x001470ec` `lui $v0, 0x4307` → `lui $v0, 0x4312`
- `0x00147154` `lui $v0, 0x438b` → `lui $v0, 0x4386`
- `0x001471bc` `addiu $v0, $zero, 0x12d` → `ori $v0, $zero, 0x123`
- `0x001473d8` `lui $v0, 0x4362` → `lui $v0, 0x4367`

## func_001474f0 (0x001475e8)

- `0x001475e8` `lui $v0, 0x439f` → `lui $v0, 0x43a5`
- `0x00147658` `addiu $v0, $zero, 0x155` → `ori $v0, $zero, 0x160`
- `0x001476d4` `lui $v0, 0x43f2` → `lui $v0, 0x43ed`
- `0x00147744` `addiu $v0, $zero, 0x1fb` → `ori $v0, $zero, 0x1f1`
- `0x00147cd8` `lui $v0, 0x4278` → `lui $v0, 0x4200`
- `0x00147ea4` `lui $v0, 0x42e0` → `lui $v0, 0x42f8`
- `0x00147f08` `lui $v0, 0x4307` → `lui $v0, 0x4312`
- `0x00147f6c` `lui $v0, 0x438b` → `lui $v0, 0x4386`
- `0x00147fd0` `addiu $v0, $zero, 0x12d` → `ori $v0, $zero, 0x123`
- `0x001481dc` `lui $v0, 0x4362` → `lui $v0, 0x4367`

## func_001482f0 (0x001483e4)

- `0x001483e4` `lui $v0, 0x42e0` → `lui $v0, 0x42f8`
- `0x00148450` `lui $v0, 0x4307` → `lui $v0, 0x4312`
- `0x001484bc` `lui $v0, 0x438b` → `lui $v0, 0x4386`
- `0x00148528` `addiu $v0, $zero, 0x12d` → `ori $v0, $zero, 0x123`
- `0x0014876c` `lui $v0, 0x4362` → `lui $v0, 0x4367`

## func_00148880 (0x00148b20)

- `0x00148b20` `lui $v0, 0x41a0` → `lui $v0, 0x4040`
- `0x00148b58` `lui $v0, 0x42c2` → `lui $v0, 0x42b2`
- `0x00148bb8` `lui $v0, 0x42f4` → `lui $v0, 0x42dc`

## func_00148c10 (0x00148d00)

- `0x00148d00` `lui $v0, 0x42e0` → `lui $v0, 0x42f8`
- `0x00148d6c` `lui $v0, 0x4307` → `lui $v0, 0x4312`
- `0x00148dd8` `lui $v0, 0x438b` → `lui $v0, 0x4386`
- `0x00148e44` `addiu $v0, $zero, 0x12d` → `ori $v0, $zero, 0x123`
- `0x00149084` `lui $v0, 0x4362` → `lui $v0, 0x4367`
- `0x00149254` `lui $v0, 0x42e0` → `lui $v0, 0x42f8`
- `0x001492bc` `lui $v0, 0x4307` → `lui $v0, 0x4312`
- `0x00149324` `addiu $v0, $zero, 0x111` → `ori $v0, $zero, 0x10c`
- `0x00149398` `addiu $v0, $zero, 0x12d` → `ori $v0, $zero, 0x123`
- `0x001495d8` `lui $v0, 0x4362` → `lui $v0, 0x4367`
- `0x0014964c` `addiu $v0, $zero, 0x231` → `ori $v0, $zero, 0x225`

## func_001496f0 (0x001497dc)

- `0x001497dc` `lui $v0, 0x439f` → `lui $v0, 0x43a5`
- `0x00149844` `addiu $v0, $zero, 0x155` → `ori $v0, $zero, 0x160`
- `0x001498b8` `lui $v0, 0x43f2` → `lui $v0, 0x43ed`
- `0x00149920` `addiu $v0, $zero, 0x1fb` → `ori $v0, $zero, 0x1f1`
- `0x00149e14` `lui $v0, 0x4278` → `lui $v0, 0x4200`
- `0x00149fe0` `lui $v0, 0x42e0` → `lui $v0, 0x42f8`
- `0x0014a04c` `lui $v0, 0x4307` → `lui $v0, 0x4312`
- `0x0014a0b8` `addiu $v0, $zero, 0x111` → `ori $v0, $zero, 0x10c`
- `0x0014a12c` `addiu $v0, $zero, 0x12d` → `ori $v0, $zero, 0x123`
- `0x0014a374` `lui $v0, 0x4362` → `lui $v0, 0x4367`
- `0x0014a3ec` `addiu $v0, $zero, 0x231` → `ori $v0, $zero, 0x225`

## func_0014a490 (0x0014a570)

- `0x0014a570` `lui $v0, 0x439f` → `lui $v0, 0x43a5`
- `0x0014a5d4` `addiu $v0, $zero, 0x155` → `ori $v0, $zero, 0x160`
- `0x0014a640` `lui $v0, 0x43f2` → `lui $v0, 0x43ed`
- `0x0014a6a4` `addiu $v0, $zero, 0x1fb` → `ori $v0, $zero, 0x1f1`
- `0x0014ab5c` `lui $v0, 0x4278` → `lui $v0, 0x4200`
- `0x0014ad2c` `lui $v0, 0x42e0` → `lui $v0, 0x42f8`
- `0x0014ad9c` `lui $v0, 0x4307` → `lui $v0, 0x4312`
- `0x0014ae0c` `addiu $v0, $zero, 0x111` → `ori $v0, $zero, 0x10c`
- `0x0014ae88` `addiu $v0, $zero, 0x12d` → `ori $v0, $zero, 0x123`
- `0x0014b0e8` `lui $v0, 0x4362` → `lui $v0, 0x4367`
- `0x0014b164` `addiu $v0, $zero, 0x231` → `ori $v0, $zero, 0x225`

## func_0014b210 (0x0014b30c)

- `0x0014b30c` `lui $v0, 0x42e0` → `lui $v0, 0x42f8`
- `0x0014b37c` `lui $v0, 0x4307` → `lui $v0, 0x4312`
- `0x0014b3ec` `lui $v0, 0x438b` → `lui $v0, 0x4386`
- `0x0014b45c` `addiu $v0, $zero, 0x12d` → `ori $v0, $zero, 0x123`
- `0x0014b6b0` `lui $v0, 0x4362` → `lui $v0, 0x4367`
- `0x0014b880` `lui $v0, 0x42e0` → `lui $v0, 0x42f8`
- `0x0014b8e4` `lui $v0, 0x4307` → `lui $v0, 0x4312`
- `0x0014b948` `addiu $v0, $zero, 0x111` → `ori $v0, $zero, 0x10c`
- `0x0014b9b4` `addiu $v0, $zero, 0x12d` → `ori $v0, $zero, 0x123`
- `0x0014bbdc` `lui $v0, 0x4362` → `lui $v0, 0x4367`
- `0x0014bc4c` `addiu $v0, $zero, 0x231` → `ori $v0, $zero, 0x225`

## func_0014bce0 (0x0014bdd4)

- `0x0014bdd4` `lui $v0, 0x42e0` → `lui $v0, 0x42f8`
- `0x0014be40` `lui $v0, 0x4307` → `lui $v0, 0x4312`
- `0x0014beac` `addiu $v0, $zero, 0x111` → `ori $v0, $zero, 0x10c`
- `0x0014bf24` `addiu $v0, $zero, 0x12d` → `ori $v0, $zero, 0x123`
- `0x0014c174` `lui $v0, 0x4362` → `lui $v0, 0x4367`
- `0x0014c1ec` `addiu $v0, $zero, 0x231` → `ori $v0, $zero, 0x225`

## func_0014c290 (0x0014c56c)

- `0x0014c56c` `addiu $v0, $zero, 0x1cb` → `ori $v0, $zero, 0x1c6`

## func_0014f7d0 (0x00150454)

- `0x00150454` `lui $v0, 0x41a8` → `lui $v0, 0x41c8`
- `0x0015045c` `lui $v0, 0x4357` → `lui $v0, 0x436b`
- `0x001504c8` `lui $v0, 0x4383` → `lui $v0, 0x438e`
- `0x00151b44` `lui $v0, 0x439a` → `lui $v0, 0x4399`
- `0x00152150` `lui $v0, 0x439a` → `lui $v0, 0x4399`
- `0x00153884` `.word 0x0040202d` → `addiu $a0, $v0, -1`
- `0x00153e94` `.word 0x0040202d` → `addiu $a0, $v0, -1`
- `0x001545d8` `.word 0x0040202d` → `addiu $a0, $v0, -1`

## func_00154970 (0x00154e78)

- `0x00154e78` `lui $v0, 0x42cc` → `lui $v0, 0x4278`
- `0x00154eec` `lui $v0, 0x43c4` → `lui $v0, 0x43ca`

## func_00155070 (0x00155684)

- `0x00155684` `lui $v0, 0x41f8` → `lui $v0, 0x422c`

## func_00155830 (0x0015603c)

- `0x0015603c` `lui $v0, 0x42cc` → `lui $v0, 0x4278`
- `0x001560b0` `lui $v0, 0x43c4` → `lui $v0, 0x43ca`

## func_00156240 (0x00156df4)

- `0x00156df4` `lui $v0, 0x41f8` → `lui $v0, 0x422c`

## func_00156f80 (0x00157630)

- `0x00157630` `lui $v1, 0x4408` → `lui $v1, 0x4412`
- `0x00157640` `lui $v1, 0x4270` → `lui $v1, 0x4268`
- `0x001576b8` `lui $v1, 0x4408` → `lui $v1, 0x4412`
- `0x001576c8` `lui $v1, 0x4270` → `lui $v1, 0x4268`
- `0x001577d0` `addiu $v1, $zero, 0x24a` → `ori $v1, $zero, 0x220`
- `0x0015784c` `addiu $v1, $zero, 0x24a` → `ori $v1, $zero, 0x220`
- `0x001578e0` `addiu $v1, $zero, 0x24a` → `ori $v1, $zero, 0x230`
- `0x00157e5c` `lui $v1, 0x4408` → `lui $v1, 0x4412`
- `0x00157e6c` `lui $v1, 0x4270` → `lui $v1, 0x4268`
- `0x00157f50` `lui $v1, 0x4408` → `lui $v1, 0x4412`
- `0x00157f60` `lui $v1, 0x4270` → `lui $v1, 0x4268`
- `0x001580c8` `addiu $v1, $zero, 0x24a` → `ori $v1, $zero, 0x220`
- `0x001581b0` `addiu $v1, $zero, 0x24a` → `ori $v1, $zero, 0x220`
- `0x001582b0` `addiu $v1, $zero, 0x24a` → `ori $v1, $zero, 0x230`
- `0x00159270` `addiu $t0, $zero, 1` → `ori $t0, $zero, 2`
- `0x001592c0` `lui $v0, 0x40c0` → `lui $v0, 0x4040`
- `0x001592d4` `lui $v0, 0x40e0` → `lui $v0, 0x40a0`
- `0x00159380` `lui $v1, 0x4120` → `lui $v1, 0x4040`
- `0x001593a4` `lui $v1, 0x4150` → `lui $v1, 0x4140`
- `0x00159450` `lui $v1, 0x4120` → `lui $v1, 0x4040`
- `0x00159478` `lui $v1, 0x4150` → `lui $v1, 0x4140`
- `0x00159528` `lui $v1, 0x4120` → `lui $v1, 0x4040`
- `0x0015954c` `lui $v1, 0x4150` → `lui $v1, 0x4140`
- `0x001596c0` `lui $v0, 0x42ee` → `lui $v0, 0x42ea`
- `0x00159754` `lui $v0, 0x42ee` → `lui $v0, 0x42ea`
- `0x00159864` `mtc1 $v0, $f0` → `lui $v0, 0x422c`

## func_001599f0 (0x00159d30)

- `0x00159d30` `slti $v0, $s0, 0xa` → `slti $v0, $fp, 0xa`
- `0x00159d4c` `div $zero, $s0, $v1` → `div $zero, $fp, $v1`
- `0x00159d90` `div $zero, $s0, $v1` → `div $zero, $fp, $v1`
- `0x00159de8` `addiu $a2, $s0, 0xb` → `addiu $a2, $fp, 0xb`
- `0x00159e90` `slti $v0, $fp, 0xa` → `slti $v0, $s0, 0xa`
- `0x00159eac` `div $zero, $fp, $v1` → `div $zero, $s0, $v1`
- `0x00159f08` `div $zero, $fp, $v1` → `div $zero, $s0, $v1`
- `0x00159f6c` `addiu $a2, $fp, 0xb` → `addiu $a2, $s0, 0xb`
- `0x0015a0b8` `lui $v0, 0x431e` → `lui $v0, 0x431a`
- `0x0015a13c` `lui $v0, 0x4210` → `lui $v0, 0x4234`
- `0x0015a278` `lui $v0, 0x84` → `lui $v0, 0x7d`
- `0x0015a27c` `addiu $v0, $v0, -0x5560` → `addiu $v0, $v0, -0x7ad0`
- `0x0015a774` `addiu $a2, $zero, 0x54` → `ori $a2, $zero, 0x4e`
- `0x0015a7a0` `addiu $a2, $zero, 0x4e` → `ori $a2, $zero, 0x4f`
- `0x0015a7cc` `addiu $a2, $zero, 0x4f` → `ori $a2, $zero, 0x50`
- `0x0015a7f8` `addiu $a2, $zero, 0x50` → `ori $a2, $zero, 0x51`
- `0x0015a824` `addiu $a2, $zero, 0x51` → `ori $a2, $zero, 0x52`
- `0x0015a850` `addiu $a2, $zero, 0x52` → `ori $a2, $zero, 0x53`
- `0x0015a87c` `addiu $a2, $zero, 0x53` → `ori $a2, $zero, 0x54`
- `0x0015aa50` `.word 0x0040202d` → `addiu $a0, $v0, -1`
- `0x0015ab84` `.word 0x0040202d` → `addiu $a0, $v0, -1`
- `0x0015ac38` `.word 0x0040202d` → `addiu $a0, $v0, -1`
- `0x0015ace0` `.word 0x0040202d` → `addiu $a0, $v0, -1`
- `0x0015ad8c` `.word 0x0040202d` → `addiu $a0, $v0, -1`
- `0x0015ad94` `nop ` → `ori $t7, $zero, 6`
- `0x0015ad98` `bnez $v0, 0x15adc8` → `bne $v0, $t7, 0x15adc8`
- `0x0015ae28` `.word 0x0040202d` → `addiu $a0, $v0, -1`
- `0x0015ae34` `addiu $v1, $zero, 6` → `ori $v1, $zero, 5`
- `0x0015afc0` `.word 0x0040202d` → `addiu $a0, $v0, -1`
- `0x0015b24c` `lui $v0, 0x41f8` → `lui $v0, 0x422c`

## func_0015b430 (0x0015b77c)

- `0x0015b77c` `lui $v0, 0x41a8` → `lui $v0, 0x41c8`
- `0x0015b784` `lui $v0, 0x4357` → `lui $v0, 0x436b`
- `0x0015b7f0` `lui $v0, 0x4383` → `lui $v0, 0x438e`

## func_0015da70 (0x0015e0b0)

- `0x0015e0b0` `lui $v0, 0x43f4` → `lui $v0, 0x43e6`

## func_0015e150 (0x0015e648)

- `0x0015e648` `lui $v0, 0x43f4` → `lui $v0, 0x43e6`

## func_0015e6e0 (0x0015edb8)

- `0x0015edb8` `lui $v0, 0x43f4` → `lui $v0, 0x43e6`

## func_0015f320 (0x0015fa08)

- `0x0015fa08` `lui $v0, 0x43f4` → `lui $v0, 0x43e6`

## func_0015fa90 (0x0016079c)

- `0x0016079c` `lui $v0, 0x4292` → `lui $v0, 0x42b2`

## func_00161d90 (0x001631a0)

- `0x001631a0` `lui $v0, 0x4336` → `lui $v0, 0x4364`
- `0x001631d8` `lui $v0, 0x43ab` → `lui $v0, 0x43b2`
- `0x0016320c` `addiu $v0, $zero, 0x231` → `ori $v0, $zero, 0x225`
- `0x00163254` `lui $v0, 0x4368` → `lui $v0, 0x4382`
- `0x00163288` `addiu $v0, $zero, 0x1c3` → `ori $v0, $zero, 0x1c4`
- `0x001632c4` `addiu $v0, $zero, 0x231` → `ori $v0, $zero, 0x225`

## func_00169b90 (0x00169ca8)

- `0x00169ca8` `lui $v0, 0x43d0` → `lui $v0, 0x43d4`
- `0x00169d14` `addiu $a2, $zero, 0x38` → `jal 0x685bd0`
- `0x00169d18` `mov.s $f12, $f21` → `ori $a2, $zero, 0x38`

## func_0016a700 (0x0016a764)

- `0x0016a764` `addiu $v0, $zero, 0x21d` → `ori $v0, $zero, 0x22c`
- `0x0016a88c` `addiu $v1, $zero, 0x20d` → `ori $v1, $zero, 0x21c`

## func_0016c2f0 (0x0016c434)

- `0x0016c434` `lui $a0, 0x84` → `lui $a0, 0x7d`
- `0x0016c438` `addiu $a0, $a0, -0x5560` → `addiu $a0, $a0, -0x7ad0`
- `0x0016c458` `sltiu $v1, $a1, 0x23` → `sltiu $v1, $a1, 0x46`

## func_00183be0 (0x00183c44)

- `0x00183c44` `addiu $v0, $zero, 0x203` → `ori $v0, $zero, 0x22d`
- `0x00183cb4` `lui $v0, 0x4405` → `ori $v0, $zero, 0x23e`
- `0x00183cc0` `add.s $f12, $f0, $f21` → `j 0x685bc0`
- `0x00183cc4` `andi $a3, $s3, 0xff` → `nop `
- `0x00183d4c` `addiu $v0, $zero, 0x22d` → `ori $v0, $zero, 0x203`
- `0x00183d9c` `addiu $v0, $zero, 0x23e` → `lui $v0, 0x4405`
- `0x00183da8` `cvt.s.w $f0, $f0` → `nop `

## func_00183f60 (0x00183fd0)

- `0x00183fd0` `addiu $v0, $zero, 0x20d` → `ori $v0, $zero, 0x1e2`
- `0x00184044` `lui $v0, 0x43e2` → `lui $v0, 0x43f9`
- `0x0018408c` `lui $v0, 0x4403` → `lui $v0, 0x43f9`
- `0x001840d4` `addiu $v0, $zero, 0x1ef` → `ori $v0, $zero, 0x1f2`
- `0x00184120` `addiu $v0, $zero, 0x1f3` → `ori $v0, $zero, 0x1f2`
- `0x0018416c` `addiu $v0, $zero, 0x1d3` → `ori $v0, $zero, 0x1f2`
- `0x001841b8` `lui $v0, 0x4404` → `lui $v0, 0x43f9`
- `0x00184200` `addiu $v0, $zero, 0x1eb` → `ori $v0, $zero, 0x1f2`
- `0x0018424c` `lui $v0, 0x43fa` → `lui $v0, 0x43f9`

## func_00217780 (0x00217888)

- `0x00217888` `lui $v1, 0x4190` → `lui $v1, 0x4198`
- `0x002178d0` `lui $v1, 0x4190` → `lui $v1, 0x4198`
- `0x002179fc` `lui $v1, 0x42a4` → `lui $v1, 0x42f6`

## func_0021f410 (0x00221980)

- `0x00221980` `nop ` → `lw $a0, 0x463c($s0)`

## func_002265d0 (0x002265d0)

- `0x002265d0` `addiu $sp, $sp, -0xa0` → `addiu $sp, $sp, -0xb0`
- `0x00226614` `nop ` → `sb $a0, 0xa0($sp)`
- `0x00226be0` `mtc1 $v0, $f0` → `jal 0x685c34`
- `0x00226be4` `nop ` → `lbu $a0, 0xa0($sp)`
- `0x00226c08` `mtc1 $v0, $f0` → `jal 0x685c34`
- `0x00226c0c` `nop ` → `lbu $a0, 0xa0($sp)`
- `0x00226d2c` `lui $v0, 0x42a4` → `jal 0x685c48`
- `0x00226d30` `sw $v0, 0x88($sp)` → `lui $v0, 0x42a4`
- `0x002273ec` `mtc1 $v0, $f0` → `jal 0x685c60`
- `0x002273f0` `nop ` → `lbu $a0, 0xa0($sp)`
- `0x002277ec` `addiu $sp, $sp, 0xa0` → `addiu $sp, $sp, 0xb0`

## func_0022a2b0 (0x0022a52c)

- `0x0022a52c` `lui $v1, 0x439c` → `lui $v1, 0x43ac`
- `0x0022a740` `lui $v1, 0x4393` → `lui $v1, 0x43a3`
- `0x0022a824` `addiu $v0, $zero, 0x13b` → `ori $v0, $zero, 0x15b`
- `0x0022ab90` `lui $v1, 0x4393` → `lui $v1, 0x43a3`
- `0x0022ac60` `addiu $v0, $zero, 0x13b` → `ori $v0, $zero, 0x15b`

## func_0022c2d0 (0x0022c2d0)

- `0x0022c2d0` `addiu $sp, $sp, -0x70` → `addiu $sp, $sp, -0x80`
- `0x0022c2f0` `nop ` → `sb $a0, 0x70($sp)`
- `0x0022c424` `lui $v0, 0x4305` → `j 0x685c04`
- `0x0022c428` `sw $v0, 0x58($sp)` → `lui $v0, 0x4305`
- `0x0022c4c4` `lui $v1, 0x43c8` → `j 0x685c1c`
- `0x0022c4c8` `sw $v1, 0x50($sp)` → `lui $v1, 0x43c8`
- `0x0022c588` `addiu $sp, $sp, 0x70` → `addiu $sp, $sp, 0x80`

## brPanel00236390 (0x0023769c)

- `0x0023769c` `addiu $v1, $zero, 0x175` → `ori $v1, $zero, 0x1a0`
- `0x00237798` `addiu $v0, $zero, 0x189` → `ori $v0, $zero, 0x1b4`
- `0x002377c8` `addiu $v0, $zero, 0x191` → `ori $v0, $zero, 0x1bc`

## func_002392d0 (0x0023b168)

- `0x0023b168` `sw $zero, 0xb4($sp)` → `lui $v1, 0xc120`
- `0x0023b170` `lui $v0, 0x4230` → `lui $v0, 0x4258`
- `0x0023b184` `nop ` → `sw $v1, 0xb4($sp)`
- `0x0023b2b8` `sw $zero, 0xb4($sp)` → `lui $v1, 0xc120`
- `0x0023b2c0` `lui $v0, 0x4230` → `lui $v0, 0x4258`
- `0x0023b2d4` `nop ` → `sw $v1, 0xb4($sp)`
- `0x0023b408` `sw $zero, 0xb4($sp)` → `lui $v1, 0xc120`
- `0x0023b410` `lui $v0, 0x4230` → `lui $v0, 0x4258`
- `0x0023b424` `nop ` → `sw $v1, 0xb4($sp)`
- `0x0023b530` `lui $v0, 0x43ca` → `lui $v0, 0x43c4`
- `0x0023b53c` `lui $v0, 0x4230` → `lui $v0, 0x4258`
- `0x0023b674` `lui $v0, 0x43ca` → `lui $v0, 0x43c4`
- `0x0023b680` `lui $v0, 0x4230` → `lui $v0, 0x4258`
- `0x0023b7b8` `lui $v0, 0x43ca` → `lui $v0, 0x43c4`
- `0x0023b7c4` `lui $v0, 0x4230` → `lui $v0, 0x4258`

## func_0023c3a0 (0x0023c42c)

- `0x0023c42c` `lui $v0, 0x424c` → `lui $v0, 0x4260`
- `0x0023c454` `lui $v0, 0x4250` → `lui $v0, 0x4264`
- `0x0023c47c` `lui $v0, 0x4296` → `lui $v0, 0x428c`

## func_0023ca10 (0x0023cc94)

- `0x0023cc94` `lui $v1, 0x4230` → `lui $v0, 0x4258`

## func_0023cda0 (0x0023cff8)

- `0x0023cff8` `lui $v1, 0x423c` → `lui $v1, 0x4290`
- `0x0023d024` `lui $v1, 0x4230` → `lui $v1, 0x4258`

## func_0023dac0 (0x0023e388)

- `0x0023e388` `lui $v0, 0x42b2` → `lui $v0, 0x42ba`
- `0x0023e3a0` `lui $v0, 0x42b2` → `lui $v0, 0x42ba`

## func_0023f010 (0x0023f12c)

- `0x0023f12c` `lui $v0, 0x42b2` → `lui $v0, 0x42ba`

## func_0023f1d0 (0x0023f2e8)

- `0x0023f2e8` `lui $v0, 0x42b2` → `lui $v0, 0x42ba`

## func_00265030 (0x00265264)

- `0x00265264` `b 0x265ae4` → `j 0x7c8e38`

## func_002760f0 (0x00276230)

- `0x00276230` `lui $v1, 0x4300` → `lui $v1, 0x42be`
- `0x002762fc` `addiu $v1, $zero, 0x167` → `ori $v1, $zero, 0x129`
- `0x00276578` `lui $v1, 0x4300` → `lui $v1, 0x42be`
- `0x00276638` `addiu $v1, $zero, 0x167` → `ori $v1, $zero, 0x129`

## func_002791b0 (0x00279248)

- `0x00279248` `jal 0x3b0970` → `jal 0x685bf8`
- `0x00279264` `nop ` → `sw $zero, -0x46b8($gp)`

## func_00279330 (0x002793d4)

- `0x002793d4` `jal 0x3b0970` → `jal 0x685bf8`
- `0x002793f0` `nop ` → `sw $zero, -0x46b8($gp)`

## func_003d06d0 (0x003d1fac)

- `0x003d1fac` `addiu $a0, $s2, 0x1f2` → `addiu $a0, $s2, 0x1db`
- `0x003d1fcc` `addiu $a0, $s2, 0x237` → `addiu $a0, $s2, 0x22e`
- `0x003d2004` `addiu $a0, $s2, 0x165` → `addiu $a0, $s2, 0x189`
- `0x003d2008` `addiu $a1, $s1, 0x19f` → `addiu $a1, $s1, 0x19c`
- `0x003d2024` `addiu $a0, $s2, 0x1f2` → `addiu $a0, $s2, 0x1db`
- `0x003d2044` `addiu $a0, $s2, 0x237` → `addiu $a0, $s2, 0x22e`
- `0x003d207c` `addiu $a0, $s2, 0x1f2` → `addiu $a0, $s2, 0x1db`
- `0x003d209c` `addiu $a0, $s2, 0x237` → `addiu $a0, $s2, 0x22e`
- `0x003d20d4` `addiu $a0, $s2, 0x1ef` → `addiu $a0, $s2, 0x1db`
- `0x003d20d8` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003d20f4` `addiu $a0, $s2, 0x233` → `addiu $a0, $s2, 0x22e`
- `0x003d20f8` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003d212c` `addiu $a0, $s2, 0x233` → `addiu $a0, $s2, 0x22e`
- `0x003d2130` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003d2164` `addiu $a0, $s2, 0x1ef` → `addiu $a0, $s2, 0x1db`
- `0x003d2168` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003d2184` `addiu $a0, $s2, 0x233` → `addiu $a0, $s2, 0x22e`
- `0x003d2188` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`

## func_003dfae0 (0x003dfd30)

- `0x003dfd30` `addiu $t2, $zero, -0x60` → `j 0x685bdc`
- `0x003dfd34` `mov.s $f15, $f14` → `addiu $t2, $zero, -0x82`
- `0x003dfd84` `addiu $t2, $zero, -0x71` → `addiu $t2, $zero, -0x6c`
- `0x003dfe54` `addiu $t2, $zero, -0x4f` → `addiu $t2, $zero, -0x5b`

## func_003e6130 (0x003e673c)

- `0x003e673c` `addiu $a1, $s1, 0x19` → `addiu $a1, $s1, 0x15`
- `0x003e683c` `addiu $a1, $s1, 0x18` → `addiu $a1, $s1, 0x14`
- `0x003e6888` `addiu $a0, $s2, 0x1ef` → `addiu $a0, $s2, 0x1db`
- `0x003e688c` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e68a8` `addiu $a0, $s2, 0x233` → `addiu $a0, $s2, 0x22e`
- `0x003e68ac` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e6918` `addiu $a0, $s2, 0x156` → `addiu $a0, $s2, 0x155`
- `0x003e691c` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e6938` `addiu $a0, $s2, 0x1ef` → `addiu $a0, $s2, 0x1db`
- `0x003e693c` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e6958` `addiu $a0, $s2, 0x233` → `addiu $a0, $s2, 0x22e`
- `0x003e695c` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e6980` `addiu $a0, $s2, 0x1ef` → `addiu $a0, $s2, 0x1db`
- `0x003e6984` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e69a0` `addiu $a0, $s2, 0x233` → `addiu $a0, $s2, 0x22e`
- `0x003e69a4` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e69ec` `addiu $a0, $s2, 0x192` → `addiu $a0, $s2, 0x1a5`
- `0x003e69f0` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e6a0c` `addiu $a0, $s2, 0x233` → `addiu $a0, $s2, 0x22e`
- `0x003e6a10` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e6a58` `addiu $a0, $s2, 0x1f2` → `addiu $a0, $s2, 0x1db`
- `0x003e6a78` `addiu $a0, $s2, 0x1ef` → `addiu $a0, $s2, 0x1db`
- `0x003e6a7c` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e6a98` `addiu $a0, $s2, 0x233` → `addiu $a0, $s2, 0x22e`
- `0x003e6a9c` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e6ae4` `addiu $a0, $s2, 0x233` → `addiu $a0, $s2, 0x22e`
- `0x003e6ae8` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e6b30` `addiu $a0, $s2, 0x1ef` → `addiu $a0, $s2, 0x1db`
- `0x003e6b34` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e6b50` `addiu $a0, $s2, 0x233` → `addiu $a0, $s2, 0x22e`
- `0x003e6b54` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e6b9c` `addiu $a0, $s2, 0x1ef` → `addiu $a0, $s2, 0x1df`
- `0x003e6ba0` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e6bbc` `addiu $a0, $s2, 0x233` → `addiu $a0, $s2, 0x22e`
- `0x003e6bc0` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e6c08` `addiu $a0, $s2, 0x233` → `addiu $a0, $s2, 0x22e`
- `0x003e6c0c` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e6c54` `addiu $a0, $s2, 0x1ef` → `addiu $a0, $s2, 0x1db`
- `0x003e6c58` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e6c74` `addiu $a0, $s2, 0x233` → `addiu $a0, $s2, 0x22e`
- `0x003e6c78` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e6cc0` `addiu $a0, $s2, 0x1ef` → `addiu $a0, $s2, 0x1d5`
- `0x003e6cc4` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`
- `0x003e6ce0` `addiu $a0, $s2, 0x233` → `addiu $a0, $s2, 0x22e`
- `0x003e6ce4` `addiu $a1, $s1, 0x199` → `addiu $a1, $s1, 0x19c`

## func_003f3fc0 (0x003f40d8)

- `0x003f40d8` `addiu $a0, $v0, 0x89` → `addiu $a0, $v0, 0x115`
- `0x003f40e4` `addiu $a2, $zero, 0x70` → `ori $a2, $zero, 0xeb`

## func_003f6f20 (0x003f70ec)

- `0x003f70ec` `addiu $a0, $s4, 0x89` → `addiu $a0, $s4, 0x70`

## func_003f7730 (0x003f7848)

- `0x003f7848` `addiu $a1, $s3, 0xc` → `addiu $a1, $s3, 0xb`

## func_003fa210 (0x003fa2d4)

- `0x003fa2d4` `addiu $v1, $zero, -0xc8` → `addiu $v1, $zero, -0x115`
- `0x003fa318` `lui $v1, 0x4080` → `lui $v1, 0x4017`
- `0x003fa328` `lui $v1, 0xc30c` → `lui $v1, 0xc36d`

## func_00405f70 (0x004063d4)

- `0x004063d4` `addiu $a0, $s4, 0x1f7` → `addiu $a0, $s4, 0x220`
- `0x00406444` `addiu $a0, $s4, 0x202` → `addiu $a0, $s4, 0x1d9`

## func_004064e0 (0x004067d8)

- `0x004067d8` `addiu $a0, $s6, 0xa4` → `addiu $a0, $s6, 0xa0`
- `0x0040680c` `addiu $a0, $s6, 0xc7` → `addiu $a0, $s6, 0xc1`

## func_00406aa0 (0x00406bcc)

- `0x00406bcc` `addiu $a0, $s3, 0x212` → `addiu $a0, $s3, 0x23c`
- `0x00406c2c` `addiu $a0, $s3, 0x23c` → `addiu $a0, $s3, 0x212`

## func_00416d20 (0x00416e8c)

- `0x00416e8c` `addiu $a0, $s4, 0x1d` → `addiu $a0, $s4, 0x6e`
- `0x00416e90` `addiu $a1, $s3, 0x9c` → `addiu $a1, $s3, 0xa1`
- `0x00416eb8` `addiu $a0, $s4, 0xc` → `addiu $a0, $s4, 0x5f`
- `0x00416ebc` `addiu $a1, $s3, 0x9c` → `addiu $a1, $s3, 0xa1`
- `0x00416ee8` `addiu $a0, $s4, 0x21` → `addiu $a0, $s4, 0x79`
- `0x00416eec` `addiu $a1, $s3, 0x9c` → `addiu $a1, $s3, 0xa1`
- `0x00416f2c` `addiu $a0, $s4, 0x5f` → `addiu $a0, $s4, 0x2c`
- `0x00416f30` `addiu $a1, $s3, 0x9f` → `addiu $a1, $s3, 0x9a`
- `0x00416f58` `addiu $a0, $s4, 0x50` → `addiu $a0, $s4, 0x1b`
- `0x00416f5c` `addiu $a1, $s3, 0x9f` → `addiu $a1, $s3, 0x9a`
- `0x00416f88` `addiu $a0, $s4, 0x6a` → `addiu $a0, $s4, 0x30`
- `0x00416f8c` `addiu $a1, $s3, 0x9f` → `addiu $a1, $s3, 0x9a`

## func_0041f370 (0x0041f57c)

- `0x0041f57c` `addiu $a0, $s4, 0x79` → `addiu $a0, $s4, 0xa9`
- `0x0041f5c0` `addiu $a0, $s4, 0xa9` → `addiu $a0, $s4, 0x79`
- `0x0041f630` `addiu $a0, $s4, -0x25` → `addiu $a0, $s4, -0x2c`
- `0x0041f6bc` `addiu $a0, $s4, 0xf4` → `addiu $a0, $s4, 0xed`

## func_0041f940 (0x0041fb10)

- `0x0041fb10` `addiu $a0, $s1, 0x79` → `addiu $a0, $s1, 0xa9`
- `0x0041fb58` `jal 0x40e3c0` → `nop `
- `0x0041fb74` `addiu $a0, $s1, 0xa9` → `addiu $a0, $s1, 0x79`
- `0x0041fbe4` `addiu $a0, $s1, -0x25` → `addiu $a0, $s1, -0x2c`

## func_00420a20 (0x00420c38)

- `0x00420c38` `addiu $a0, $s2, 0xfc` → `addiu $a0, $s2, 0x10b`
- `0x00420ce8` `addiu $a0, $s2, 0xfc` → `addiu $a0, $s2, 0x10b`

## func_0045ace0 (0x0045ae5c)

- `0x0045ae5c` `slti $v1, $s2, 9` → `slti $v1, $s2, 7`
- `0x0045aeac` `slti $v1, $v1, 9` → `slti $v1, $v1, 7`

## func_00501c38 (0x00501d8c)

- `0x00501d8c` `bnez $v0, 0x501d78` → `j 0x7c8e84`

## func_00501df8 (0x0050224c)

- `0x0050224c` `bnez $v0, 0x502238` → `j 0x7c8ea8`

## Added segment 0x009acc80, 12288 bytes

```
009acc80  sra      $zero, $zero, 1
009acc84  sra      $zero, $zero, 1
```
