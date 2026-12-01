import pandas as pd
from split_grouped import group_records, manifest, training_view
from metrik import report, wilson, report_gold

def test_protocol():
    data=[]
    for i in range(192):
        label=['promosi','nonpromosi'][i%2]
        data.append([str(i),f'd{i}.co.id',' '.join(f't{i}x{j}' for j in range(32)),'',label,'manusia','dev','media'])
    cols=['id','domain','teks','grup_asal','label','mutu','reservasi','jenis']
    d=pd.DataFrame(data,columns=cols)
    baseline=d.iloc[0].copy()
    def add(id,**fields):
        row=baseline.copy()
        row.update(pd.Series(fields))
        row.id=id
        return row
    extras=[add('near',domain='beda.net',teks=baseline.teks+' extra'),
            add('diag',domain='gambar.org',reservasi='diagnostik',grup_asal='jembatan',teks='contoh diagnostik terkunci'),
            add('bridge',domain='sub.beda.net',grup_asal='jembatan',teks='teks penghubung yang berbeda'),
            add('dup',domain='copy.org'),add('silver',domain='latih.net',mutu='silver',teks='data silver satu contoh baru'),
            add('gold',domain='baru.net',reservasi='gold_baru',teks='panel emas baru'),
            add('calon',domain='sub.baru.net',reservasi='gold_baru',mutu='silver',teks='masih perlu konfirmasi'),
            add('bentrok',domain='beda.org',label='nonpromosi',teks=d.iloc[3].teks,mutu='silver'),
            add('konflik',domain='lain.org',label='promosi',teks=d.iloc[3].teks)]
    allrows=pd.concat([d,pd.DataFrame(extras)],ignore_index=True)
    groups,edges=group_records(allrows)
    assert edges>=1
    assert groups.set_index('id').loc[['0','near','diag','bridge','dup'],'status'].eq('benturan_reservasi').all()
    assert groups.set_index('id').loc[['3','bentrok','konflik'],'status'].eq('konflik_label').all()
    out,_=manifest(groups,folds=3,seeds=(19,43),minimum=10)
    assert len(out)==len(groups)*6
    train=training_view(allrows,out,19,1)
    assert 'silver' in set(train.id) and 'gold' not in set(train.id)
    try:
        report_gold(out[out.seed.eq(19)&out.fold.eq(1)],pd.DataFrame({'id':['gold'],'prediksi':['promosi']}),['gold'])
    except ValueError as e:
        assert 'Grup independen' in str(e)
    else:
        raise AssertionError('Gold satu kelas harus ditolak')
    assert out[out.id.eq('calon')].set.eq('cadangan_gold').all()
    assert out[out.id.eq('gold')].set.eq('gold').all()
    assert out[out.id.eq('silver')].set.eq('latih').all()
    for _,rows in out.groupby('seed'):
        assert rows[rows.set.eq('validasi')].id.is_unique
    pred=pd.DataFrame({'id':range(4),'grup':['a','b','c','d'],'label':['promosi','promosi','nonpromosi','nonpromosi'],'prediksi':['promosi','nonpromosi','nonpromosi','nonpromosi']})
    assert report(pred,100)['cm']==[[2,0],[1,1]]
    assert .70<wilson(9,9)[0]<.71
    assert wilson(46,93)[1]-wilson(46,93)[0]<=.20
if __name__=='__main__':
    test_protocol()
    print('Semua pemeriksaan fixture lulus.')
